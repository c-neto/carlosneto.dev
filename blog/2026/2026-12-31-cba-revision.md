---
tags: backstage, cncf, certification, exam-revision
date: "2026-12-31"
category: Kubernetes
author: Carlos Neto
title: "CBA Revision: The Certified Backstage Associate Exam, Domain by Domain"
description: "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain."
og:title: "CBA Revision: The Certified Backstage Associate Exam, Domain by Domain"
og:description: "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/31*

---

# CBA Revision: The Certified Backstage Associate Exam, Domain by Domain

This blog post covers my revision for the Certified Backstage Associate (CBA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(cba-infrastructure)=
## Backstage Infrastructure (22%)

> *A React Frontend and a Node.js Backend Read One Merged Configuration*

[Backstage](https://backstage.io/docs/overview/what-is-backstage) is an open source framework for building internal developer portals, created at Spotify and hosted by the CNCF. It gathers services, documentation, and tooling in one place, so developers find who owns what and create new services from approved templates instead of asking around. Its core features are the [Software Catalog](#cba-catalog), Software Templates, TechDocs, and Search.

Backstage isn't installed as a product but generated as an app you own, with `npx @backstage/create-app@latest`. The app is a monorepo with a **frontend** in `packages/app`, a React single-page app, and a **backend** in `packages/backend`, a Node.js service that hosts the backend plugins. In development they run on ports 3000 and 7007, and in production the backend also serves the built frontend.

Configuration lives in `app-config.yaml`, and files passed later, such as `app-config.local.yaml` or `app-config.production.yaml`, are merged on top of it. Values can come from environment variables with `${VAR}`. Development uses an in-memory SQLite database, and production uses PostgreSQL.

Let's see a production configuration in practice.

```yaml
app:
  baseUrl: https://backstage.example.com         # the frontend URL
backend:
  baseUrl: https://backstage.example.com         # same host in production, the backend serves the frontend
  listen:
    port: 7007
  database:
    client: pg                                   # better-sqlite3 in development
    connection:
      host: ${POSTGRES_HOST}                     # from an environment variable
      user: ${POSTGRES_USER}
      password: ${POSTGRES_PASSWORD}
integrations:
  github:
    - host: github.com
      token: ${GITHUB_TOKEN}                     # reads repos for the catalog and templates
auth:
  providers:
    github:
      production:
        clientId: ${AUTH_GITHUB_CLIENT_ID}
        clientSecret: ${AUTH_GITHUB_CLIENT_SECRET}
proxy:
  endpoints:
    /grafana:
      target: https://grafana.example.com        # frontend plugins call it through the backend
```

The **proxy** lets frontend plugins reach third-party APIs through the backend, so tokens stay on the server. **Auth providers**, such as GitHub, Google, or Okta, sign users in, and a sign-in resolver maps each identity to a `User` entity in the catalog.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Backstage is a framework you generate into your own app, not a packaged product.
- The frontend is React, and the backend is Node.js hosting backend plugins.
- `app-config.yaml` is merged with later files, and `${VAR}` reads environment variables.
- Development uses SQLite in memory, and production uses PostgreSQL.
- The proxy keeps third-party tokens on the backend.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| What Backstage is | A framework for building internal developer portals |
| Create an app | `npx @backstage/create-app@latest` |
| Frontend package | `packages/app`, React |
| Backend package | `packages/backend`, Node.js |
| Development ports | 3000 frontend, 7007 backend |
| Production frontend | Served by the backend |
| Configuration merge | `app-config.yaml`, then each `--config` file in order |
| Local overrides | `app-config.local.yaml`, not committed |
| Environment variables | `${VAR}` in the YAML |
| Database | SQLite for development, PostgreSQL for production |
| Call an external API from the frontend | The proxy, `proxy.endpoints` |
| Link a signed-in user to the catalog | Sign-in resolver |
| Source code access | `integrations` with tokens or apps |

**My Doubts**

<TODO>

(cba-development)=
## Backstage Development Workflow (24%)

> *Yarn Workspaces Build It, and One Docker Image Ships It*

The development workflow is how you run, build, test, and ship your Backstage app. It's a TypeScript monorepo managed with **Yarn** workspaces and the `backstage-cli`, so every package, the app, the backend, and each plugin, builds and tests the same way.

`yarn install` installs dependencies, `yarn start` runs the frontend and backend together with hot reload, and `yarn tsc` checks types across the repo. `yarn new` scaffolds a plugin or package, and `yarn backstage-cli versions:bump` upgrades every `@backstage/*` package together, since they're released as a set.

For production, `yarn build:backend` bundles the backend with the frontend, and the `packages/backend/Dockerfile` turns it into an image. The default is a **host build**, compiled on the machine or CI and copied into the image, and a **multi-stage build** compiles inside Docker instead.

```bash
yarn install --immutable                                     # exact versions from yarn.lock
yarn start                                                   # frontend and backend, hot reload
yarn tsc                                                     # type check the whole repo
yarn test                                                    # Jest
yarn lint                                                    # ESLint
yarn new                                                     # scaffold a plugin or package
yarn backstage-cli versions:bump                             # upgrade all @backstage packages
yarn build:backend                                           # bundle for production
docker image build . -f packages/backend/Dockerfile --tag backstage   # host build image
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- Backstage apps are TypeScript monorepos managed with Yarn workspaces.
- `yarn start` runs both halves in development.
- `yarn new` scaffolds plugins, and `versions:bump` upgrades all Backstage packages together.
- `yarn build:backend` plus the backend Dockerfile produces the production image.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Package manager | Yarn, with workspaces |
| Language | TypeScript |
| Run locally | `yarn start` |
| Type check | `yarn tsc` |
| Tests | `yarn test`, Jest |
| New plugin | `yarn new` |
| Upgrade Backstage | `yarn backstage-cli versions:bump` |
| Reproducible install | `yarn install --immutable` |
| Production bundle | `yarn build:backend` |
| Docker image | `packages/backend/Dockerfile`, host build or multi-stage |
| Node.js version | An active LTS release |

**My Doubts**

<TODO>

(cba-catalog)=
## Backstage Catalog (22%)

> *Every Entity Is a YAML File Next to the Code It Describes*

The [Software Catalog](https://backstage.io/docs/features/software-catalog/) is the central registry of everything in the organization's software, such as services, websites, APIs, infrastructure, teams, and people. Each item is an **entity** described in a `catalog-info.yaml` file, usually next to its code, so ownership and metadata stay versioned with the project.

The core kinds are **Component** (software such as a service or website), **API**, **Resource** (infrastructure such as a database), **System** (a group of components and APIs), **Domain** (a business area), **Group**, **User**, **Location** (points to other entity files), and **Template**. Let's see entities in practice.

```yaml
apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: shop
  namespace: default                               # the default namespace
  annotations:
    github.com/project-slug: example/shop          # links the repo
    backstage.io/techdocs-ref: dir:.               # docs live in this repo
    backstage.io/kubernetes-id: shop               # the Kubernetes plugin finds the pods
spec:
  type: service                                    # free text, service and website are common
  lifecycle: production                            # experimental, production, deprecated
  owner: group:default/payments                    # an entity reference
  system: checkout
  providesApis: [shop-api]
  dependsOn: [resource:default/shop-db]
---
apiVersion: backstage.io/v1alpha1
kind: API
metadata:
  name: shop-api
spec:
  type: openapi                                    # also asyncapi, graphql, grpc
  lifecycle: production
  owner: group:default/payments
  definition:
    $text: ./openapi.yaml                          # loaded from a file
```

Entities enter the catalog three ways. They're **registered manually** in the UI with the URL of a `catalog-info.yaml`, listed as static `catalog.locations` in `app-config.yaml`, or **discovered automatically** by entity providers, such as GitHub discovery for repositories and the GitHub, LDAP, or Microsoft Graph providers for users and groups.

Each entity goes through ingestion, **processing** by processors that validate it and emit relations, and **stitching** into the final entity. `catalog.rules` lists which kinds may be ingested, so an entity of a kind not allowed for its location never appears. Processing errors show on the entity and in the backend logs.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Each entity is a `catalog-info.yaml` file, usually next to its code.
- Components, APIs, and Resources group into Systems and Domains, owned by Groups.
- Entities come from manual registration, static locations, or entity providers.
- Processors validate entities and build relations, then stitching produces the final entity.
- `catalog.rules` decides which kinds can be ingested.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Entity file | `catalog-info.yaml` |
| `apiVersion` | `backstage.io/v1alpha1` |
| Required fields | `apiVersion`, `kind`, `metadata.name` |
| Default namespace | `default` |
| Entity reference | `kind:namespace/name`, such as `component:default/shop` |
| Software unit | Component |
| Infrastructure such as a database | Resource |
| Group of components and APIs | System |
| Business area | Domain |
| Lifecycle values | `experimental`, `production`, `deprecated` |
| Register by hand | "Register existing component" in the UI |
| Register in config | `catalog.locations` |
| Automatic discovery | Entity providers, such as GitHub discovery |
| Users and groups from an IdP | GitHub org, LDAP, or Microsoft Graph providers |
| Kind not appearing | Not allowed by `catalog.rules` |
| TechDocs location | `backstage.io/techdocs-ref` annotation |

**My Doubts**

<TODO>

(cba-customizing)=
## Customizing Backstage (32%)

> *Plugins Are the Unit of Everything, on the Frontend and the Backend*

Customizing Backstage is changing what the portal shows and does, and in Backstage almost everything is a **plugin**. A **frontend plugin** is React code that adds pages, entity tabs, or cards, and a **backend plugin** adds API routes and background work to the backend. Most features come as a pair, such as `@backstage/plugin-kubernetes` and `@backstage/plugin-kubernetes-backend`.

Installing a plugin means adding the package to the right workspace and wiring it in. A frontend plugin goes into `packages/app`, and its components are added to `App.tsx` for pages or `EntityPage.tsx` for entity tabs. A backend plugin goes into `packages/backend` and is added with one line in its `index.ts`.

```typescript
// packages/backend/src/index.ts, the new backend system
import { createBackend } from '@backstage/backend-defaults';

const backend = createBackend();
backend.add(import('@backstage/plugin-catalog-backend'));          // core plugins
backend.add(import('@backstage/plugin-scaffolder-backend'));
backend.add(import('@backstage/plugin-techdocs-backend'));
backend.add(import('@backstage/plugin-kubernetes-backend'));       // installed with yarn --cwd packages/backend add
backend.start();
```

Frontend code uses React with [Material UI](https://mui.com/) and Backstage's `core-components`, such as `Page`, `Header`, `Content`, `InfoCard`, and `Table`. A custom theme is created with `createUnifiedTheme` and a palette, then registered in the app's `themes`. Backend plugins get services such as the logger, database, config, and HTTP router by dependency injection.

**Software Templates** create new projects from a skeleton. A `Template` entity has `parameters`, a JSON Schema form the user fills in, and `steps`, actions such as `fetch:template`, `publish:github`, and `catalog:register`. Custom actions are written with `createTemplateAction`.

```yaml
apiVersion: scaffolder.backstage.io/v1beta3
kind: Template
metadata:
  name: node-service
spec:
  owner: group:default/platform
  type: service
  parameters:
    - title: Service details
      required: [name]
      properties:
        name: {type: string, title: Name}
  steps:
    - id: fetch
      action: fetch:template                     # renders the skeleton with the inputs
      input:
        url: ./skeleton
        values: {name: "${{ parameters.name }}"}
    - id: publish
      action: publish:github                     # creates the repository
      input:
        repoUrl: github.com?owner=example&repo=${{ parameters.name }}
    - id: register
      action: catalog:register                   # adds it to the catalog
      input:
        repoContentsUrl: ${{ steps.publish.output.repoContentsUrl }}
        catalogInfoPath: /catalog-info.yaml
```

[TechDocs](https://backstage.io/docs/features/techdocs/) is docs-like-code. Markdown and an `mkdocs.yml` live in the repo, MkDocs builds them, and the `backstage.io/techdocs-ref` annotation links them to the entity. The `local` builder builds inside Backstage, and the recommended production setup builds in CI with `techdocs-cli` and publishes to storage such as S3 or GCS. **Search** indexes the catalog and TechDocs through collators, with Lunr in memory by default and PostgreSQL or Elasticsearch for production.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Frontend plugins add React pages and cards, and backend plugins add routes and jobs.
- Frontend plugins are wired in `App.tsx` and `EntityPage.tsx`, and backend plugins with `backend.add`.
- Themes come from `createUnifiedTheme`, and UI pieces from Material UI and `core-components`.
- Templates have JSON Schema `parameters` and action `steps`.
- TechDocs builds MkDocs sites, locally or in CI with `techdocs-cli`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Frontend versus backend plugin | React UI in `packages/app` versus API routes in `packages/backend` |
| Add a page | Route in `App.tsx` |
| Add an entity tab or card | `EntityPage.tsx` |
| Add a backend plugin | `backend.add(import('<package>'))` |
| Install into a workspace | `yarn --cwd packages/app add <package>` |
| UI library | Material UI and `@backstage/core-components` |
| Custom theme | `createUnifiedTheme` with a palette |
| Backend services | Injected, such as logger, database, config, httpRouter |
| Template kind | `scaffolder.backstage.io/v1beta3`, `Template` |
| Template form | `parameters`, JSON Schema |
| Built-in actions | `fetch:template`, `publish:github`, `catalog:register` |
| Custom action | `createTemplateAction` |
| TechDocs engine | MkDocs, with `mkdocs.yml` |
| TechDocs in production | Build in CI with `techdocs-cli`, publish to S3 or GCS, `builder: external` |
| Search engines | Lunr (default), PostgreSQL, Elasticsearch or OpenSearch |

**My Doubts**

<TODO>

## References

- [Certified Backstage Associate (CBA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-backstage-associate-cba/)
- [Prep Course Certified Backstage Associate (CBA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Backstage-Associate-CBA-Certification/index)
- [Exam Overview (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Backstage-Associate-CBA-Certification/Introduction/Exam-Overview/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [What Is Backstage (Backstage)](https://backstage.io/docs/overview/what-is-backstage)
- [Architecture Overview (Backstage)](https://backstage.io/docs/overview/architecture-overview)
- [Static Configuration (Backstage)](https://backstage.io/docs/conf/)
- [Deploying with Docker (Backstage)](https://backstage.io/docs/deployment/docker)
- [Software Catalog (Backstage)](https://backstage.io/docs/features/software-catalog/)
- [Descriptor Format of Catalog Entities (Backstage)](https://backstage.io/docs/features/software-catalog/descriptor-format)
- [The Life of an Entity (Backstage)](https://backstage.io/docs/features/software-catalog/life-of-an-entity)
- [Backend System (Backstage)](https://backstage.io/docs/backend-system/)
- [Software Templates (Backstage)](https://backstage.io/docs/features/software-templates/)
- [TechDocs (Backstage)](https://backstage.io/docs/features/techdocs/)
- [Search (Backstage)](https://backstage.io/docs/features/search/)

---

> *I'm Carlos Neto, and this blog is where I share my experiences and open source contributions. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/).*

---

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "CBA Revision: The Certified Backstage Associate Exam, Domain by Domain",
      "description": "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain.",
      "datePublished": "2026-12-31",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-31-cba-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-31-cba-revision/",
      "keywords": ["Backstage", "CBA", "Certified Backstage Associate", "Developer Portal", "Certification"],
      "author": {"@id": "https://carlosneto.dev/#person"}
    },
    {
      "@type": "Person",
      "@id": "https://carlosneto.dev/#person",
      "name": "Carlos Neto",
      "url": "https://carlosneto.dev/",
      "sameAs": ["https://www.linkedin.com/in/c-neto/", "https://github.com/c-neto"]
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://carlosneto.dev/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://carlosneto.dev/blog/"},
        {"@type": "ListItem", "position": 3, "name": "CBA Revision: The Certified Backstage Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
