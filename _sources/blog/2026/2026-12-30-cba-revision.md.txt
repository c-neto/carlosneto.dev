---
tags: kubernetes, revision
date: "2026-12-30"
author: Carlos Neto
title: "CBA Revision: Certified Backstage Associate"
card: "Using Backstage isn't the same as building on it. The CBA knows the difference."
description: "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain."
og:title: "CBA Revision: Certified Backstage Associate"
og:description: "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/30*

---

# CBA Revision: Certified Backstage Associate

Revision for the Certified Backstage Associate (CBA) exam, with domain summaries, animations, exam cues, and study Q&A.

(cba-infrastructure)=
## Backstage Infrastructure (22%)

> *A React Frontend and a Node.js Backend Read One Merged Configuration*

[Backstage](https://backstage.io/docs/overview/what-is-backstage) is an open source framework for building internal developer portals, created at Spotify and hosted by the [CNCF](https://www.cncf.io/projects/backstage/). It gathers services, documentation, and tooling in one place, so developers find who owns what and create new services from approved templates instead of asking around.

| Core feature | What it does |
| --- | --- |
| [Software Catalog](https://backstage.io/docs/features/software-catalog/) | Tracks ownership and metadata of all software |
| [Software Templates](https://backstage.io/docs/features/software-templates/) | Create new projects from a skeleton |
| [TechDocs](https://backstage.io/docs/features/techdocs/) | Publishes documentation kept next to the code |
| [Search](https://backstage.io/docs/features/search/) | Searches the catalog, the docs, and other sources |

Backstage isn't installed as a finished product. `npx @backstage/create-app@latest` [generates an app](https://backstage.io/docs/getting-started/) that you own, change, and deploy, as a single repository with several packages.

The app has a [client-server architecture](https://backstage.io/docs/overview/architecture-overview). The **frontend** in `packages/app` is a [React](https://react.dev/) single-page app that runs in the browser, and the **backend** in `packages/backend` is a [Node.js](https://nodejs.org/) service that hosts the backend plugins, talks to the database, and calls other systems.

In development the frontend listens on port 3000 and the backend on port 7007, as two processes. In production the backend also serves the built frontend, so one container is enough. The [database](https://backstage.io/docs/getting-started/config/database) is [SQLite](https://sqlite.org/) in memory for development and [PostgreSQL](https://www.postgresql.org/) for production.

[Configuration](https://backstage.io/docs/conf/) lives in YAML files shared by both sides. Without flags, the backend loads `app-config.yaml` and then `app-config.local.yaml`, which is ignored by Git. Passing any [`--config` flag](https://backstage.io/docs/conf/writing) replaces that default, so every file has to be listed, and the last one wins.

Files are merged object by object, while arrays and single values are replaced whole. `APP_CONFIG_app_baseUrl` style environment variables override every file, `${VAR}` reads a variable inside a value, and `$env`, `$file`, and `$include` load values from elsewhere.

The frontend only receives the keys that the [configuration schema](https://backstage.io/docs/conf/defining#visibility) marks as visible to it, so secrets stay on the backend. `yarn backstage-cli config:check` validates the files against the schema.

Let's see a production configuration in practice.

```yaml
app:
  baseUrl: https://backstage.example.com         # the frontend URL
backend:
  baseUrl: https://backstage.example.com         # same host, the backend serves the frontend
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
  environment: production                        # which block of each provider is used
  providers:
    github:
      production:
        clientId: ${AUTH_GITHUB_CLIENT_ID}
        clientSecret: ${AUTH_GITHUB_CLIENT_SECRET}
        signIn:
          resolvers:
            - resolver: emailMatchingUserEntityProfileEmail   # login to User entity
proxy:
  endpoints:
    /grafana:
      target: https://grafana.example.com        # served at /api/proxy/grafana
      credentials: require                       # the default, callers must be signed in
```

An [integration](https://backstage.io/docs/integrations/) lets Backstage read from and write to a source code system. An [auth provider](https://backstage.io/docs/auth/), such as GitHub, Google, or Okta, signs users in, and a [sign-in resolver](https://backstage.io/docs/auth/identity-resolver) maps that login to a `User` entity. The guest provider is for local development.

The [proxy](https://backstage.io/docs/plugins/proxying) lets a frontend plugin reach a third-party API through the backend, so the token for that API never reaches the browser. Signing in doesn't limit what a user can do, which is the job of the [permission framework](https://backstage.io/docs/permissions/overview).

To [deploy](https://backstage.io/docs/deployment/) it, you run the backend image with a PostgreSQL database and the production configuration, for example on [Kubernetes](https://backstage.io/docs/deployment/k8s). The backend answers health probes on [`/.backstage/health/v1/readiness`](https://backstage.io/docs/backend-system/core-services/root-health) and `/liveness`.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Backstage is a framework you generate into your own app, not a packaged product.
- The frontend is React in the browser, and the backend is Node.js hosting backend plugins.
- Configuration files are merged, and later files and `APP_CONFIG_` variables win.
- Development uses SQLite in memory, and production uses PostgreSQL.
- The proxy keeps third-party tokens on the backend.
- Sign-in identifies users, and permissions limit what they can do.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| What Backstage is | A framework for building internal developer portals |
| "Backstage is a ready-made SaaS product" | False. You generate, own, and deploy the app |
| Core features | Catalog, Templates, TechDocs, Search |
| Create an app | `npx @backstage/create-app@latest` |
| Architecture | Client-server, React frontend and Node.js backend |
| Frontend package | `packages/app` |
| Backend package | `packages/backend` |
| Development ports | 3000 frontend, 7007 backend |
| Production frontend | Served by the backend |
| Default files loaded | `app-config.yaml` and `app-config.local.yaml` |
| "`--config` adds to the default files" | False. It replaces them |
| Arrays in merged files | Replaced, not concatenated |
| Highest priority | `APP_CONFIG_` environment variables |
| Value from the environment | `${VAR}` |
| Validate configuration | `yarn backstage-cli config:check` |
| "All configuration is visible to the frontend" | False. Only keys marked as visible |
| Database | SQLite in memory for development, PostgreSQL for production |
| Call an external API from the frontend | The proxy, under `/api/proxy` |
| Default proxy `credentials` | `require` |
| Link a signed-in user to the catalog | Sign-in resolver |
| Who can do what | Permission framework |
:::

**My Doubts**

<TODO>

(cba-development)=
## Backstage Development Workflow (24%)

> *Yarn Workspaces Build It, and One Docker Image Ships It*

The development workflow is how you run, build, test, and ship your Backstage app. It is a [TypeScript](https://www.typescriptlang.org/) monorepo managed with [Yarn workspaces](https://yarnpkg.com/concepts/workspaces) and the [`backstage-cli`](https://backstage.io/docs/tooling/cli/overview), so the app, the backend, and each plugin are built and tested the same way.

| Path | What it holds |
| --- | --- |
| `packages/app` | The frontend |
| `packages/backend` | The backend and its Dockerfile |
| `plugins/` | Your own plugins |
| `app-config.yaml` | Configuration |
| `package.json`<br>`yarn.lock` | Workspaces and scripts<br>Exact dependency versions |

You need one of the two latest [LTS versions of Node.js](https://backstage.io/docs/overview/versioning-policy#nodejs-releases) and Yarn 4, enabled through [Corepack](https://github.com/nodejs/corepack). `yarn install` downloads the dependencies of all packages at once, and `yarn --cwd packages/app add` installs one into a single package.

`yarn tsc` compiles the whole repository with the TypeScript compiler. It reports type errors and writes type declarations to `dist-types/`, which the production build uses. `yarn start` doesn't type check, so a type error can run locally and still fail in CI.

```bash
corepack enable                                              # provides the right Yarn
yarn install --immutable                                     # exact versions from yarn.lock
yarn start                                                   # frontend and backend, hot reload
yarn tsc                                                     # type check, writes dist-types
yarn test                                                    # Jest
yarn lint                                                    # ESLint
yarn new                                                     # scaffold a plugin or package
yarn backstage-cli versions:bump                             # upgrade all @backstage packages
yarn build:backend                                           # bundle for production
docker image build . -f packages/backend/Dockerfile --tag backstage   # host build image
```

Backstage releases its packages together, monthly on the main line and weekly on `next`. [`versions:bump`](https://backstage.io/docs/getting-started/keeping-backstage-updated) moves every `@backstage` dependency to a matching release, which avoids mixing versions by hand.

There are two ways to [build the image](https://backstage.io/docs/deployment/docker). In the **host build**, which is the recommended one, you install, type check, and build on the machine or in CI, and the Dockerfile only copies the result. A **multi-stage build** does all of it inside Docker.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Backstage apps are TypeScript monorepos managed with Yarn workspaces.
- `yarn start` runs both halves in development, and `yarn tsc` checks types.
- `yarn new` scaffolds plugins, and `versions:bump` upgrades all Backstage packages together.
- A host build runs `yarn install`, `yarn tsc`, and `yarn build:backend` before Docker.
- A multi-stage build compiles inside Docker.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Package manager | Yarn, with workspaces |
| Language | TypeScript |
| Node.js version | One of the two latest LTS versions |
| Run locally | `yarn start` |
| Type check | `yarn tsc` |
| "`yarn start` fails on type errors" | False. Run `yarn tsc` |
| Tests and lint | `yarn test`, `yarn lint` |
| New plugin or package | `yarn new` |
| Add a dependency to the frontend | `yarn --cwd packages/app add <package>` |
| Upgrade Backstage | `yarn backstage-cli versions:bump` |
| Reproducible install | `yarn install --immutable` |
| Production bundle | `yarn build:backend` |
| Dockerfile location | `packages/backend/Dockerfile` |
| Recommended image build | Host build |
| Steps before `docker build` in a host build | `yarn install`, `yarn tsc`, `yarn build:backend` |
:::

**My Doubts**

<TODO>

(cba-catalog)=
## Backstage Catalog (22%)

> *Every Entity Is a YAML File Next to the Code It Describes*

The [Software Catalog](https://backstage.io/docs/features/software-catalog/) is the central registry of an organization's software and of the teams that own it. It answers who owns a service, where its code and docs are, and what depends on it. Each item is an **entity**, usually described in a `catalog-info.yaml` file next to its code.

| Kind | Describes |
| --- | --- |
| [Component<br>API<br>Resource](https://backstage.io/docs/features/software-catalog/system-model) | Software such as a service or website<br>An interface between components<br>Infrastructure such as a database |
| [System<br>Domain](https://backstage.io/docs/features/software-catalog/system-model#ecosystem-modeling) | Components that work together<br>A business area |
| [Group<br>User](https://backstage.io/docs/features/software-catalog/system-model#organizational-entities) | A team<br>A person |
| [Location](https://backstage.io/docs/features/software-catalog/system-model#location) | A pointer to other entity files |
| [Template](https://backstage.io/docs/features/software-templates/writing-templates) | A recipe to create new software |

Every entity has the same [envelope](https://backstage.io/docs/features/software-catalog/descriptor-format), `apiVersion`, `kind`, `metadata`, and `spec`. A name has 1 to 63 letters and digits, separated by `-`, `_`, or `.`, and is unique per kind and namespace.

Let's see a Component and its API.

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
  type: service                                    # required, free text
  lifecycle: production                            # required, such as experimental or deprecated
  owner: group:default/payments                    # required, an entity reference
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

An [entity reference](https://backstage.io/docs/features/software-catalog/references) has the form `[kind:][namespace/]name`, with `default` as the namespace when it is left out. The catalog turns fields such as `owner` and `dependsOn` into [relations](https://backstage.io/docs/features/software-catalog/well-known-relations) in both directions, such as `ownedBy` and `ownerOf`.

[Annotations](https://backstage.io/docs/features/software-catalog/well-known-annotations) connect an entity to plugins and external systems.

| Annotation | What it does |
| --- | --- |
| `backstage.io/techdocs-ref` | Where the documentation source is |
| `backstage.io/kubernetes-id` | Which Kubernetes objects belong to it |
| `github.com/project-slug` | Which GitHub repository it has |
| `backstage.io/managed-by-location` | Where it was read from, added by the catalog |
| `backstage.io/orphan` | Nothing keeps it registered, added by the catalog |

Entities enter the catalog in three ways. They are **registered manually** in the UI with the URL of a `catalog-info.yaml`, listed as static `catalog.locations`, or **ingested automatically** by [entity providers](https://backstage.io/docs/features/software-catalog/external-integrations/), such as [GitHub discovery](https://backstage.io/docs/integrations/github/discovery) for repositories.

Users and teams usually come from an identity system, through the providers for [GitHub organizations](https://backstage.io/docs/integrations/github/org), [LDAP](https://backstage.io/docs/integrations/ldap/org), or [Microsoft Entra ID](https://backstage.io/docs/integrations/azure/org). Each provider is a backend module that has to be installed.

[`catalog.rules`](https://backstage.io/docs/features/software-catalog/configuration) lists the kinds that may be ingested. By default only `Component`, `API`, and `Location` are allowed, and setting the key replaces that list. A location can allow extra kinds of its own.

Let's see static locations and rules.

```yaml
catalog:
  rules:
    - allow: [Component, API, System, Resource, Location]   # replaces the default list
  locations:
    - type: url                                             # a file in a repository
      target: https://github.com/example/org/blob/main/org.yaml
      rules:
        - allow: [Group, User]                              # extra kinds, only from here
    - type: file                                            # a file on the backend's disk
      target: ../../examples/entities.yaml
```

Each entity goes through [three stages](https://backstage.io/docs/features/software-catalog/life-of-an-entity). **Ingestion** fetches the raw data, **processing** validates it and emits relations, errors, and child entities, and **stitching** assembles the final entity. Processing repeats on an interval, so a change in Git shows up by itself.

When an entity is missing, check the errors on its `Location`, the backend logs, the [unprocessed entities](https://backstage.io/docs/features/software-catalog/unprocessed-entities) page, and `catalog.rules`. Orphaned entities are removed by default. Deleting an entity that a location still declares only brings it back, so you unregister the location instead.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Each entity is a YAML document, usually in a `catalog-info.yaml` next to its code.
- Components, APIs, and Resources group into Systems and Domains, owned by Groups.
- Entities come from manual registration, static locations, or entity providers.
- Ingestion fetches, processing validates and relates, and stitching assembles.
- Only Component, API, and Location are allowed until `catalog.rules` says otherwise.
- Annotations connect entities to plugins.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Why the catalog | Ownership and discovery of all software |
| Entity file | `catalog-info.yaml` |
| `apiVersion` of catalog kinds | `backstage.io/v1alpha1` |
| Required in every entity | `apiVersion`, `kind`, `metadata.name` |
| Required in a Component spec | `type`, `lifecycle`, `owner` |
| Name length | 1 to 63 characters |
| Default namespace | `default` |
| Entity reference | `kind:namespace/name`, such as `component:default/shop` |
| Software unit | Component |
| Infrastructure such as a database | Resource |
| Group of components, APIs, and resources | System |
| Business area | Domain |
| Lifecycle values | `experimental`, `production`, `deprecated` |
| Register by hand | "Register Existing Component" in the UI |
| Register in configuration | `catalog.locations`, type `url` or `file` |
| Automatic ingestion | Entity providers |
| Users and groups | GitHub org, LDAP, or Microsoft Entra ID providers |
| Kinds allowed by default | `Component`, `API`, `Location` |
| "`catalog.rules` adds to the default kinds" | False. It replaces them |
| Ingestion stages | Ingestion, processing, stitching |
| "A deleted entity is gone for good" | False. A location that declares it brings it back |
| Orphaned entities | Removed automatically by default |
| TechDocs location | `backstage.io/techdocs-ref` |
:::

**My Doubts**

<TODO>

(cba-customizing)=
## Customizing Backstage (32%)

> *Plugins Are the Unit of Everything, on the Frontend and the Backend*

Customizing Backstage is changing what the portal shows and does, and almost every feature is a [plugin](https://backstage.io/docs/plugins/). A **frontend plugin** is React code that adds pages, entity tabs, or cards. A **backend plugin** adds API routes and background jobs to the backend.

Many features come as a pair, such as `@backstage/plugin-kubernetes` and `@backstage/plugin-kubernetes-backend`. A plugin can be **standalone**, running only in the browser, **service backed**, calling a service your organization runs, or **third-party backed**, calling one outside it.

A frontend plugin is installed into `packages/app`. New apps use the [new frontend system](https://backstage.io/docs/frontend-system/), which [discovers installed plugins](https://backstage.io/docs/frontend-system/building-apps/installing-plugins) with `app.packages: all` and configures their pages and cards under `app.extensions` in `app-config.yaml`.

In the old frontend system, which many apps still use, you wire each plugin in code, with a route in `App.tsx` for a page and an entry in `EntityPage.tsx` for an entity tab or card.

A backend plugin goes into `packages/backend` and takes one line in its `index.ts` with the [backend system](https://backstage.io/docs/backend-system/). A [module](https://backstage.io/docs/backend-system/architecture/modules) adds features to a plugin through its [extension points](https://backstage.io/docs/backend-system/architecture/extension-points), such as a new provider for the catalog.

```typescript
// packages/backend/src/index.ts
import { createBackend } from '@backstage/backend-defaults';

const backend = createBackend();
backend.add(import('@backstage/plugin-app-backend'));                    // serves the frontend
backend.add(import('@backstage/plugin-catalog-backend'));                // a plugin
backend.add(import('@backstage/plugin-catalog-backend-module-github'));  // a module of it
backend.add(import('@backstage/plugin-scaffolder-backend'));             // Software Templates
backend.add(import('@backstage/plugin-techdocs-backend'));
backend.add(import('@backstage/plugin-kubernetes-backend'));
backend.start();
```

Your own plugins start with `yarn new`. They are created with `createFrontendPlugin` or `createBackendPlugin`, and a backend plugin asks for [core services](https://backstage.io/docs/backend-system/core-services/index), such as the logger, database, config, and HTTP router, by dependency injection.

Frontend code is React with [Material UI](https://mui.com/) and Backstage's [`core-components`](https://backstage.io/storybook/), such as `Page`, `Header`, `Content`, `InfoCard`, and `Table`. Let's see a card for the entity page.

```tsx
import { useEntity } from '@backstage/plugin-catalog-react';
import { InfoCard } from '@backstage/core-components';
import Typography from '@material-ui/core/Typography';

export const OwnerCard = () => {
  const { entity } = useEntity();                      // the entity of the current page
  return (
    <InfoCard title="Owner">
      <Typography variant="body1">
        {String(entity.spec?.owner ?? 'unknown')}
      </Typography>
    </InfoCard>
  );
};
```

A [custom theme](https://backstage.io/docs/conf/user-interface/) for Material UI is built with `createUnifiedTheme` and a palette, then registered in the app. Backstage is also adding its own design system, Backstage UI, themed with CSS variables.

[Software Templates](https://backstage.io/docs/features/software-templates/) create new projects. A `Template` entity has `parameters`, a [JSON Schema](https://json-schema.org/) form that the user fills in, and `steps` that run in order in the backend, using [actions](https://backstage.io/docs/features/software-templates/builtin-actions). Custom actions are written with [`createTemplateAction`](https://backstage.io/docs/features/software-templates/writing-custom-actions).

```yaml
apiVersion: scaffolder.backstage.io/v1beta3
kind: Template
metadata:
  name: node-service
spec:
  owner: group:default/platform
  type: service
  parameters:                                    # the form
    - title: Service details
      required: [name]
      properties:
        name: {type: string, title: Name}
  steps:                                         # run in order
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

[TechDocs](https://backstage.io/docs/features/techdocs/) is docs as code. Markdown and an `mkdocs.yml` live in the repository, [MkDocs](https://www.mkdocs.org/) builds them into HTML, and the `backstage.io/techdocs-ref` annotation links them to the entity.

With `builder: local`, the default, Backstage builds the docs itself. The [recommended setup](https://backstage.io/docs/features/techdocs/architecture) builds them in CI with [`techdocs-cli`](https://backstage.io/docs/features/techdocs/cli), publishes to storage such as S3 or GCS, and sets `builder: external` so Backstage only reads.

[Search](https://backstage.io/docs/features/search/) indexes content through **collators**, one per source, such as the catalog and TechDocs. The [search engine](https://backstage.io/docs/features/search/search-engines) is Lunr in memory by default, with PostgreSQL, Elasticsearch, and OpenSearch for production.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Frontend plugins add React pages and cards, and backend plugins add routes and jobs.
- New apps discover frontend plugins, and old ones wire them in `App.tsx` and `EntityPage.tsx`.
- Backend plugins and modules are added with `backend.add`.
- Cards use `useEntity`, `core-components`, and Material UI.
- Templates have JSON Schema `parameters` and action `steps`.
- TechDocs builds MkDocs sites, locally or in CI with `techdocs-cli`.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Frontend versus backend plugin | React UI in `packages/app` versus API routes in `packages/backend` |
| Plugin types | Standalone, service backed, third-party backed |
| Install into a workspace | `yarn --cwd packages/app add <package>` |
| Add a page, old frontend system | Route in `App.tsx` |
| Add an entity tab or card, old frontend system | `EntityPage.tsx` |
| New frontend system | Plugins are discovered, configured in `app.extensions` |
| Add a backend plugin | `backend.add(import('<package>'))` |
| Extend a backend plugin | A module, through extension points |
| Create a plugin | `yarn new` |
| Backend services | Injected, such as logger, database, config, httpRouter |
| Entity of the current page | `useEntity()` |
| UI libraries | Material UI and `@backstage/core-components` |
| Custom theme | `createUnifiedTheme` with a palette |
| Template `apiVersion` | `scaffolder.backstage.io/v1beta3` |
| Template form | `parameters`, JSON Schema |
| Template actions | `fetch:template`, `publish:github`, `catalog:register` |
| Custom action | `createTemplateAction` |
| TechDocs engine | MkDocs, with `mkdocs.yml` |
| Default TechDocs builder | `local` |
| TechDocs in production | Build in CI, publish to storage, `builder: external` |
| "Search needs Elasticsearch" | False. Lunr is the default |
| What feeds the search index | Collators |
:::

**My Doubts**

<TODO>

(cba-defaults)=
## Extra: Backstage Defaults Cheatsheet

The values the exam may ask about:

| Setting | Default |
| --- | --- |
| Frontend port in development | 3000 |
| Backend port | 7007 |
| Configuration files | `app-config.yaml`, `app-config.local.yaml` |
| Development database | SQLite in memory |
| Entity namespace | `default` |
| Kinds allowed in the catalog | `Component`, `API`, `Location` |
| Orphaned entities | Removed |
| Proxy `credentials` | `require` |
| TechDocs `builder` | `local` |
| Search engine | Lunr |

## References

- [Certified Backstage Associate (CBA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-backstage-associate-cba/)
- [CBA Curriculum (CNCF)](https://github.com/cncf/curriculum/blob/main/CBA_Curriculum.pdf)
- [Prep Course Certified Backstage Associate (CBA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Backstage-Associate-CBA-Certification/index)
- [Exam Overview (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Backstage-Associate-CBA-Certification/Introduction/Exam-Overview/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [What Is Backstage (Backstage)](https://backstage.io/docs/overview/what-is-backstage)
- [Architecture Overview (Backstage)](https://backstage.io/docs/overview/architecture-overview)
- [Writing Configuration (Backstage)](https://backstage.io/docs/conf/writing)
- [Deploying with Docker (Backstage)](https://backstage.io/docs/deployment/docker)
- [Descriptor Format of Catalog Entities (Backstage)](https://backstage.io/docs/features/software-catalog/descriptor-format)
- [The Life of an Entity (Backstage)](https://backstage.io/docs/features/software-catalog/life-of-an-entity)
- [Catalog Configuration (Backstage)](https://backstage.io/docs/features/software-catalog/configuration)
- [Configure App with Plugins (Backstage)](https://backstage.io/docs/getting-started/configure-app-with-plugins)
- [Backend System (Backstage)](https://backstage.io/docs/backend-system/)
- [Software Templates (Backstage)](https://backstage.io/docs/features/software-templates/)
- [TechDocs Architecture (Backstage)](https://backstage.io/docs/features/techdocs/architecture)
- [Search Engines (Backstage)](https://backstage.io/docs/features/search/search-engines)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "CBA Revision: Certified Backstage Associate",
      "description": "My revision notes for the Certified Backstage Associate (CBA) exam, one section per domain, from app-config and the Yarn workflow to the software catalog, plugins, templates, and TechDocs, with exam cues for each domain.",
      "datePublished": "2026-12-30",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-30-cba-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-30-cba-revision/",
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
        {"@type": "ListItem", "position": 3, "name": "CBA Revision: Certified Backstage Associate"}
      ]
    }
  ]
}
</script>
```
