// EXAMPLE - assign the built-in "Allowed locations" policy at a management group.
// Deploy: az deployment mg create --management-group-id acme --location <region> \
//           --template-file policy-allowed-locations.bicep --parameters allowedLocations='["westeurope","northeurope"]'
// The built-in definition ID below is the documented "Allowed locations" policy; confirm it in
// the Azure Policy built-in reference before use.
targetScope = 'managementGroup'

@description('Azure regions where resources may be deployed.')
@minLength(1)
param allowedLocations array

@description('Enforcement mode: Default (deny) or DoNotEnforce (audit-like rollout).')
@allowed([
  'Default'
  'DoNotEnforce'
])
param enforcementMode string = 'DoNotEnforce'

resource allowedLocationsAssignment 'Microsoft.Authorization/policyAssignments@2024-04-01' = {
  name: 'allowed-locations'
  properties: {
    displayName: 'Allowed locations'
    description: 'Restrict resource deployment to approved regions (data residency).'
    policyDefinitionId: tenantResourceId('Microsoft.Authorization/policyDefinitions', 'e56962a6-4747-49cd-b67b-bf8b01975c4c')
    enforcementMode: enforcementMode
    parameters: {
      listOfAllowedLocations: {
        value: allowedLocations
      }
    }
  }
}
