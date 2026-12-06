# Crossplane. A Universal Control Plane API for Cloud Computing. Crossplane Workloads Definitions

1. [Introduction](#introduction)
2. [Demo. YAML Your Cloud. Managing Cloud-Hosted Resources from Kubernetes](#demo-yaml-your-cloud-managing-cloud-hosted-resources-from-kubernetes)
3. [Videos](#videos)

## Introduction

- [crossplane.io](https://www.crossplane.io) Crossplane is an open source Kubernetes add-on that supercharges your Kubernetes clusters enabling you to provision and manage infrastructure, services, and applications from kubectl.
- [Crossplane, a Universal Control Plane API for Cloud Computing](https://www.infoq.com/news/2019/01/upbound-crossplane)
- [Crossplane as an OpenShift Operator to manage and provision cloud-native services](https://blog.crossplane.io/crossplane-openshift-operator-cloud-native-services)
- [Crossplane: A Kubernetes Control Plane to Roll Your Own PaaS](https://thenewstack.io/crossplane-a-kubernetes-control-plane-to-roll-your-own-paas)
- [medium: Using Crossplane to Provision a Kubernetes Cluster in Google Cloud](https://medium.com/dzerolabs/using-crossplane-to-provision-a-kubernetes-cluster-in-google-cloud-cf5374d765ee)
- [upbound/platform-ref-multi-k8s: Upbound's reference platform for multi-cloud Kubernetes with Crossplane](https://github.com/upbound/platform-ref-multi-k8s) ==Use crossplane and provision new EKS/AKS/GKE clusters declaratively and have them continuously managed for you.==
- [itnext.io: Why do developers find Kubernetes so hard?](https://itnext.io/why-do-developers-find-kubernetes-hard-6532e8d6ce7f?gi=40eb61ef0050) And how can Crossplane Kubernetes Provider help
- [faun.pub: Defining Infrastructure Declaratively with Crossplane](https://faun.pub/defining-infrastructure-declaratively-with-crossplane-eb9e0a98ae38?gi=607761826ea1)
- [itnext.io: GitOpsify Cloud Infrastructure with Crossplane and Flux](https://itnext.io/gitopsify-cloud-infrastructure-with-crossplane-and-flux-d605d3043452?gi=1b38e5cb271b) we are going to learn how to automate the provisioning of cloud resources via Crossplane and combine it with GitOps practices.
- [symphony.is: Crossplane - The New Kid in Town](https://symphony.is/blog/crossplane---the-new-kid-in-town-)

## Demo. YAML Your Cloud. Managing Cloud-Hosted Resources from Kubernetes

- Very cool talk from @askmeegs and @shabirmean with an insightful look into the tools for managing cloud resources from Kubernetes. Great demonstration of @crossplane_io spanning your control plane across multiple clouds.
- [Presentation: YAML your cloud](https://docs.google.com/presentation/d/1IZXCiQl_NUawHMvKJANCG2_LIBZseUpY-XyPjlghj9E/edit)
- [askmeegs/yaml-your-cloud](https://github.com/meganokeefe/yaml-your-cloud) 

## Videos

??? note "Click to expand!"

    <center markdown="1">

    <iframe width="560" height="315" src="https://www.youtube.com/embed/AVHyltqgmSU" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>

    </center>

## Releases
  - **(2026)** [Crossplane v2.4.4 Security and Patch Release](https://github.com/crossplane/crossplane/releases/tag/v2.4.4) 🌟 - Security and bug-fix release for Crossplane v2.4 enforcing XR composition scope checks, tightening provider ServiceAccount RBAC bindings, and updating dependencies.
  - **(2026)** [Crossplane v2.3.8 Security and Patch Release](https://github.com/crossplane/crossplane/releases/tag/v2.3.8) 🌟 - Patch release for Crossplane v2.3 fixing namespaced XR composition scope enforcement, provider RBAC binding, and upstream dependency CVEs.
  - **(2026)** [Crossplane v1.20.15 Final EOL and Security Release](https://github.com/crossplane/crossplane/releases/tag/v1.20.15) 🌟 - Final End-of-Life (EOL) maintenance and security release for the Crossplane v1.20 series, fixing 4 RBAC security issues ahead of v2 migration.
  - **(2026)** [Crossplane v2.5.0 Release](https://github.com/crossplane/crossplane/releases/tag/v2.5.0) 🌟 - Quarterly feature release introducing function-controlled deletion, OCI digest function pinning, CompositionRevision garbage collection, and v1.20 EOL.
  - **(2026)** [Crossplane APIs v2.5.0 Release](https://github.com/crossplane/crossplane/releases/tag/apis%2Fv2.5.0) 🌟 - Go API module release for Crossplane v2.5.0, exposing updated XRD, Composition, and modern XR schema types.
  - **(2026)** [Crossplane v2.6.0-rc.0 Pre-Release](https://github.com/crossplane/crossplane/releases/tag/v2.6.0-rc.0) 🌟 - Initial release candidate for the upcoming Crossplane v2.6.0 quarterly cycle for non-production validation.
