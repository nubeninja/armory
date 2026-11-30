# EXAMPLE - Conftest (OPA/Rego v1 syntax) checks run in CI against rendered manifests.
package main

import rego.v1

workload_kinds := {"Deployment", "StatefulSet", "DaemonSet"}

deny contains msg if {
	input.kind in workload_kinds
	some c in input.spec.template.spec.containers
	not c.resources.limits.memory
	msg := sprintf("%s/%s: container %s has no memory limit", [input.kind, input.metadata.name, c.name])
}

deny contains msg if {
	input.kind in workload_kinds
	some c in input.spec.template.spec.containers
	c.securityContext.privileged == true
	msg := sprintf("%s/%s: container %s is privileged", [input.kind, input.metadata.name, c.name])
}

warn contains msg if {
	input.kind in workload_kinds
	input.spec.replicas < 2
	msg := sprintf("%s/%s: fewer than 2 replicas", [input.kind, input.metadata.name])
}
