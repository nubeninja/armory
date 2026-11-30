# EXAMPLE - folders, organization policies and Shared VPC hosts.
locals {
  folders = ["common", "network", "security", "production", "nonproduction", "development"]
  boolean_policies = [
    "iam.disableServiceAccountKeyCreation",
    "compute.skipDefaultNetworkCreation",
    "compute.requireOsLogin",
    "storage.uniformBucketLevelAccess",
    "storage.publicAccessPrevention",
  ]
  subnets = {
    prod    = { cidr = "10.128.0.0/20", host = "prod" }
    nonprod = { cidr = "10.144.0.0/20", host = "nonprod" }
  }
}

resource "google_folder" "top" {
  for_each     = toset(local.folders)
  display_name = each.value
  parent       = "organizations/${var.org_id}"
}

resource "google_org_policy_policy" "boolean" {
  for_each = toset(local.boolean_policies)
  name     = "organizations/${var.org_id}/policies/${each.value}"
  parent   = "organizations/${var.org_id}"
  spec {
    rules {
      enforce = "TRUE"
    }
  }
}

resource "google_org_policy_policy" "domain_restricted_sharing" {
  name   = "organizations/${var.org_id}/policies/iam.allowedPolicyMemberDomains"
  parent = "organizations/${var.org_id}"
  spec {
    rules {
      values {
        allowed_values = var.allowed_domain_customer_ids
      }
    }
  }
}

resource "google_org_policy_policy" "resource_locations" {
  name   = "organizations/${var.org_id}/policies/gcp.resourceLocations"
  parent = "organizations/${var.org_id}"
  spec {
    rules {
      values {
        allowed_values = var.allowed_locations
      }
    }
  }
}

resource "google_org_policy_policy" "no_vm_external_ip" {
  name   = "organizations/${var.org_id}/policies/compute.vmExternalIpAccess"
  parent = "organizations/${var.org_id}"
  spec {
    rules {
      deny_all = "TRUE"
    }
  }
}

resource "google_compute_shared_vpc_host_project" "host" {
  for_each = var.network_host_project_ids
  project  = each.value
}

resource "google_compute_network" "shared" {
  for_each                        = var.network_host_project_ids
  project                         = each.value
  name                            = "vpc-${each.key}-shared"
  auto_create_subnetworks         = false
  routing_mode                    = "GLOBAL"
  delete_default_routes_on_create = true # egress via explicit routes (Cloud NAT / NVA)
}

resource "google_compute_subnetwork" "primary" {
  for_each                 = local.subnets
  project                  = var.network_host_project_ids[each.value.host]
  name                     = "sn-${each.key}-${var.region}"
  region                   = var.region
  network                  = google_compute_network.shared[each.value.host].id
  ip_cidr_range            = each.value.cidr
  private_ip_google_access = true
  log_config {
    aggregation_interval = "INTERVAL_5_SEC"
    flow_sampling        = 0.5
    metadata             = "INCLUDE_ALL_METADATA"
  }
}
