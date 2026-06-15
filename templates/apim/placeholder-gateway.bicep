@description('Placeholder API Management service name. Replace only in a private deployment repository.')
param apimServiceName string = 'apim-placeholder'

@description('Placeholder location. Validate target region before deployment.')
param location string = 'validate-target-region'

@description('Placeholder publisher label for local review only.')
param publisherName string = 'publisher-placeholder'

resource apim 'Microsoft.ApiManagement/service@2023-09-01-preview' = {
  name: apimServiceName
  location: location
  sku: {
    name: 'Developer'
    capacity: 1
  }
  properties: {
    publisherName: publisherName
    publisherEmail: 'publisher-contact-placeholder'
  }
}

output serviceName string = apim.name
