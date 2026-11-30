# Architecture Diagrams

How to produce accurate, readable architecture diagrams in Mermaid, PlantUML, Structurizr DSL, draw.io (through the archsmith skill) and C4, and how to use the bundled generator.

## Contents
1. Diagram rules
2. Choosing the diagram type
3. Choosing the format
4. C4 model levels
5. Mermaid patterns
6. PlantUML patterns
7. Structurizr DSL pattern
8. draw.io (via archsmith)
9. Using the generator script
10. Review checklist

---

## 1. Diagram rules

Diagrams exist to make structure and flow obvious. They must be technically true.
- Show only components that exist in the design; never add decorative or aspirational boxes without labelling them "future".
- Every arrow has a direction and a label (protocol, purpose, or data). Show who initiates the connection.
- Show boundaries: accounts/subscriptions/projects, VPC/VNet, subnets/tiers, regions/AZs, trust boundaries (internet, partner, corporate), security zones.
- Mark external systems and third parties distinctly.
- Include a title, a legend where shapes or colours carry meaning, and a version/date.
- One diagram, one purpose and one level of abstraction. Split rather than cram (more than ~20 to 25 nodes is usually too many).
- Name components by role and technology ("Orders API (ECS Fargate)") not just product name.
- Data flow diagrams for threat modelling must show trust boundaries crossed by each flow.

## 2. Choosing the diagram type

| Question to answer | Diagram |
|---|---|
| What is the system and who uses it? | C4 System Context |
| What are the deployable parts and how do they talk? | C4 Container |
| What is inside one container? | C4 Component |
| Where does it run? | Deployment / infrastructure diagram |
| How is the network laid out? | Network topology (regions, VPCs, subnets, hubs, links, firewalls) |
| What happens in a specific interaction? | Sequence diagram |
| How does data move and where is it stored? | Data flow diagram |
| How does code get to production? | CI/CD workflow diagram |
| How is the cluster organised? | Kubernetes architecture (clusters, namespaces, ingress, node pools) |
| Where are the trust and security controls? | Security boundary diagram |
| What happens when, in delivery? | Roadmap / Gantt |

## 3. Choosing the format

| Format | Use when | Notes |
|---|---|---|
| Mermaid | Default; renders in GitHub, GitLab, many wikis and Markdown tools | `flowchart`, `sequenceDiagram`, `C4Context` (experimental), `gantt`, `architecture-beta` (newer; check renderer support) |
| PlantUML | Teams already using it; C4-PlantUML library; richer layout control | Needs a PlantUML server or local Java |
| Structurizr DSL | Model-based C4: one model, many views; architecture-as-code | Render with Structurizr Lite/on-premises or export to PlantUML/Mermaid |
| draw.io | Client wants editable diagrams in diagrams.net/Confluence; AWS reference-style visuals; slide tabs | Use the archsmith skill (official AWS shapes, layers, slide tabs, drawn from the repo's IaC). The bundled generator's draw.io output is a simple fallback when archsmith is not installed |
| Provider icons | Executive or client-facing infra diagrams | Use official icon sets (AWS Architecture Icons, Azure icons, Google Cloud icons) under their usage terms |
| Native PPTX shapes | Diagrams in decks | `scripts/generate_pptx.py` `architecture` slide type |

## 4. C4 model levels

1. **System Context:** the system as one box, users (people), external systems.
2. **Container:** applications and data stores (web app, API, database, queue) with technology and relationships.
3. **Component:** components inside a container.
4. **Code:** rarely needed; generated from code.
Supplementary: deployment diagrams, dynamic diagrams, system landscape.

## 5. Mermaid patterns

Infrastructure with boundaries (flowchart + subgraphs):
```mermaid
flowchart LR
  user([Customer browser])
  subgraph aws["AWS account: prod-orders (eu-west-1)"]
    subgraph edge["Edge"]
      cf[CloudFront + AWS WAF]
    end
    subgraph vpc["VPC 10.64.0.0/20"]
      subgraph pub["Public subnets (3 AZ)"]
        alb[Application Load Balancer]
      end
      subgraph app["Private app subnets"]
        svc[Orders API<br/>ECS Fargate]
      end
      subgraph data["Private data subnets"]
        db[(Aurora PostgreSQL<br/>Multi-AZ)]
      end
    end
    sm[Secrets Manager]
  end
  user -->|HTTPS 443| cf -->|HTTPS| alb -->|HTTP 8080| svc
  svc -->|TLS 5432| db
  svc -.->|GetSecretValue via VPC endpoint| sm
```

Sequence:
```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant G as API Gateway
  participant A as Orders API
  participant Q as Queue
  C->>G: POST /orders (JWT)
  G->>A: Forward (validated token)
  A->>A: Validate, persist order
  A-)Q: Publish OrderCreated
  A-->>G: 201 Created
  G-->>C: 201 Created
```

Mermaid tips: quote labels with special characters; use `<br/>` for line breaks; avoid parentheses in unquoted node text; IDs must be unique; `-.->` for async/optional; `==>` for primary path.

## 6. PlantUML patterns

C4 container with the C4-PlantUML library:
```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml
title Orders - Container diagram
Person(customer, "Customer")
System_Boundary(orders, "Orders system") {
  Container(web, "Web App", "React SPA")
  Container(api, "Orders API", "Java, ECS Fargate")
  ContainerDb(db, "Orders DB", "Aurora PostgreSQL")
  ContainerQueue(q, "Order events", "SQS")
}
System_Ext(pay, "Payment provider")
Rel(customer, web, "Uses", "HTTPS")
Rel(web, api, "Calls", "HTTPS/JSON")
Rel(api, db, "Reads/writes", "TLS")
Rel(api, q, "Publishes", "AWS SDK")
Rel(api, pay, "Authorizes payments", "HTTPS")
@enduml
```
(The `!include` pulls the library from GitHub; for offline/air-gapped use, vendor the library and pin a release tag instead of `master`.)

## 7. Structurizr DSL pattern

```
workspace "Orders" {
  model {
    customer = person "Customer"
    orders = softwareSystem "Orders" {
      api = container "Orders API" "Handles orders" "Java"
      db = container "Orders DB" "Stores orders" "PostgreSQL" "Database"
    }
    customer -> api "Places orders" "HTTPS"
    api -> db "Reads/writes" "JDBC/TLS"
  }
  views {
    systemContext orders { include * autolayout lr }
    container orders { include * autolayout lr }
    styles { element "Database" { shape cylinder } }
  }
}
```

## 8. draw.io (via archsmith)

Use the **archsmith** skill for draw.io output (`/archsmith:diagram`). It reads Terraform, CloudFormation, CDK, Helm values and workflow files, builds overview tabs with layers and optional 1920x1080 slide tabs using official AWS shapes, validates the file and writes `.drawio`. Install: `/plugin marketplace add nubeninja/archsmith`, then `/plugin install archsmith@nubeninja`.

Hand off to archsmith with: the diagram purpose and audience, the scope (architecture, network, EKS, security, CI/CD), the output folder, and any decisions that are not visible in the code. Do not hand-write draw.io XML.

Fallback only when archsmith is unavailable: the bundled generator (section 9) writes valid uncompressed `mxfile` XML with simple boxes and groups. Boundaries are vertices with `container=1`. It opens in diagrams.net and the user can refine layout and apply icon libraries. State in the response that it is a fallback.

## 9. Using the generator script

Write one model and generate all formats:

```yaml
title: Orders platform - AWS
direction: LR
groups:
  - id: aws
    label: "AWS account: prod-orders"
    kind: account
  - id: vpc
    label: "VPC 10.64.0.0/20"
    parent: aws
    kind: network
nodes:
  - {id: user, label: "Customer", kind: person}
  - {id: alb, label: "ALB", tech: "Elastic Load Balancing", group: vpc}
  - {id: api, label: "Orders API", tech: "ECS Fargate", group: vpc}
  - {id: db, label: "Orders DB", tech: "Aurora PostgreSQL", group: vpc, kind: database}
edges:
  - {from: user, to: alb, label: "HTTPS 443"}
  - {from: alb, to: api, label: "HTTP 8080"}
  - {from: api, to: db, label: "TLS 5432"}
```

```
python scripts/generate_architecture_diagrams.py model.yaml --out diagrams/ --formats mermaid,plantuml,structurizr,drawio
python scripts/validate_diagrams.py diagrams/
```
Node kinds: `service` (default), `database`, `queue`, `person`, `external`, `storage`, `firewall`. Group kinds: `account`, `region`, `network`, `subnet`, `trust`, `cluster`, `generic`. Edge `style`: `sync` (default), `async`, `data`. The validator checks syntax basics, dangling references, unlabeled edges, and missing boundaries. JSON works too; YAML needs PyYAML.

## 10. Review checklist

- [ ] Title, legend (if needed), date/version.
- [ ] Correct level of abstraction; under ~25 nodes.
- [ ] Every component exists in the design and has role + technology.
- [ ] Every edge has direction and label.
- [ ] Account/network/trust boundaries shown.
- [ ] External dependencies distinct.
- [ ] Matches the narrative text and IaC.
- [ ] Renders without errors in the target tool.
