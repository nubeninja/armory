// EXAMPLE - Azure landing zone management group hierarchy (Archwyn example engagement)
// Purpose: create the ALZ-style management group tree under the tenant root.
// Not complete: subscriptions placement, policy initiatives, connectivity and logging are
// deployed by the AVM ALZ modules or separate templates (see README).
// Deploy: az deployment tenant create --location <region> --template-file main.bicep --parameters prefix=acme
// Requires permission at tenant root scope. Verify API versions before use.
targetScope = 'tenant'

@description('Short prefix for management group IDs, for example acme.')
@minLength(2)
@maxLength(10)
param prefix string

@description('Display name of the intermediate root management group.')
param orgDisplayName string = 'Acme Group'

var tenantRootId = tenant().tenantId

var children = [
  { name: 'platform', displayName: 'Platform', parent: prefix }
  { name: 'landingzones', displayName: 'Landing Zones', parent: prefix }
  { name: 'sandbox', displayName: 'Sandbox', parent: prefix }
  { name: 'decommissioned', displayName: 'Decommissioned', parent: prefix }
]

var grandChildren = [
  { name: 'management', displayName: 'Management', parent: 'platform' }
  { name: 'connectivity', displayName: 'Connectivity', parent: 'platform' }
  { name: 'identity', displayName: 'Identity', parent: 'platform' }
  { name: 'security', displayName: 'Security', parent: 'platform' }
  { name: 'corp', displayName: 'Corp', parent: 'landingzones' }
  { name: 'online', displayName: 'Online', parent: 'landingzones' }
]

resource orgRoot 'Microsoft.Management/managementGroups@2023-04-01' = {
  name: prefix
  properties: {
    displayName: orgDisplayName
    details: {
      parent: {
        id: tenantResourceId('Microsoft.Management/managementGroups', tenantRootId)
      }
    }
  }
}

resource level1 'Microsoft.Management/managementGroups@2023-04-01' = [for mg in children: {
  name: '${prefix}-${mg.name}'
  properties: {
    displayName: mg.displayName
    details: {
      parent: {
        id: orgRoot.id
      }
    }
  }
}]

resource level2 'Microsoft.Management/managementGroups@2023-04-01' = [for mg in grandChildren: {
  name: '${prefix}-${mg.name}'
  properties: {
    displayName: mg.displayName
    details: {
      parent: {
        id: tenantResourceId('Microsoft.Management/managementGroups', '${prefix}-${mg.parent}')
      }
    }
  }
  dependsOn: [
    level1
  ]
}]

output managementGroupIds array = [for (mg, i) in grandChildren: level2[i].id]
