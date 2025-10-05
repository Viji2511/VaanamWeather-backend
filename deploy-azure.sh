#!/bin/bash
# VaanamWeather - Azure Container Instances Deployment Script

set -e

# Configuration
RESOURCE_GROUP="vaanam-weather-rg"
LOCATION="eastus"
CONTAINER_NAME="vaanam-weather-api"
ACR_NAME="vaanamweatheracr"
IMAGE_NAME="${ACR_NAME}.azurecr.io/vaanam-weather:latest"
DNS_NAME_LABEL="vaanam-weather-${RANDOM}"

echo "🌤️  VaanamWeather - Azure Deployment"
echo "===================================="

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI not found. Please install: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
    exit 1
fi

# Login to Azure (if not already logged in)
echo "🔐 Checking Azure authentication..."
az account show &> /dev/null || az login

# Create resource group
echo "📦 Creating resource group..."
az group create --name ${RESOURCE_GROUP} --location ${LOCATION}

# Create Azure Container Registry
echo "🏗️  Creating Azure Container Registry..."
az acr create \
    --resource-group ${RESOURCE_GROUP} \
    --name ${ACR_NAME} \
    --sku Basic \
    --admin-enabled true

# Login to ACR
echo "🔐 Logging in to ACR..."
az acr login --name ${ACR_NAME}

# Build and push image
echo "🏗️  Building and pushing Docker image..."
az acr build \
    --registry ${ACR_NAME} \
    --image vaanam-weather:latest \
    --file Dockerfile \
    .

# Get ACR credentials
ACR_USERNAME=$(az acr credential show --name ${ACR_NAME} --query username --output tsv)
ACR_PASSWORD=$(az acr credential show --name ${ACR_NAME} --query passwords[0].value --output tsv)

# Create Azure Key Vault for secrets
KEYVAULT_NAME="vaanam-kv-${RANDOM}"
echo "🔐 Creating Azure Key Vault..."
az keyvault create \
    --name ${KEYVAULT_NAME} \
    --resource-group ${RESOURCE_GROUP} \
    --location ${LOCATION}

# Store NASA token in Key Vault
echo "Storing NASA Earthdata token..."
az keyvault secret set \
    --vault-name ${KEYVAULT_NAME} \
    --name nasa-earthdata-token \
    --value "your_token_here"

# Deploy container instance
echo "🚀 Deploying to Azure Container Instances..."
az container create \
    --resource-group ${RESOURCE_GROUP} \
    --name ${CONTAINER_NAME} \
    --image ${IMAGE_NAME} \
    --registry-login-server ${ACR_NAME}.azurecr.io \
    --registry-username ${ACR_USERNAME} \
    --registry-password ${ACR_PASSWORD} \
    --dns-name-label ${DNS_NAME_LABEL} \
    --ports 8000 \
    --cpu 2 \
    --memory 4 \
    --environment-variables \
        HOST=0.0.0.0 \
        PORT=8000 \
    --secure-environment-variables \
        NASA_EARTHDATA_TOKEN=$(az keyvault secret show --vault-name ${KEYVAULT_NAME} --name nasa-earthdata-token --query value --output tsv)

# Get FQDN
FQDN=$(az container show \
    --resource-group ${RESOURCE_GROUP} \
    --name ${CONTAINER_NAME} \
    --query ipAddress.fqdn \
    --output tsv)

echo ""
echo "✅ Deployment complete!"
echo "🌐 Service URL: http://${FQDN}:8000"
echo "📊 Health check: http://${FQDN}:8000/api/health"
echo "📚 API docs: http://${FQDN}:8000/docs"
echo ""
echo "To view logs:"
echo "  az container logs --resource-group ${RESOURCE_GROUP} --name ${CONTAINER_NAME} --follow"
echo ""
echo "To delete resources:"
echo "  az group delete --name ${RESOURCE_GROUP} --yes --no-wait"