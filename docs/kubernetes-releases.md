# Kubernetes Releases

> **2026+ Nubenetes Architectural Blueprint — Kubernetes 1.38 (`KEP-3541` Beta) StatefulSet `Recreate` Update Strategy:** `StatefulSetRecreateStrategy` graduates to Beta by default in Kubernetes 1.38, adding `spec.updateStrategy.type: Recreate` to delete all old-revision pods (including stuck `ImagePullBackOff` or `Pending` pods), wait for full termination with zero mixed-version overlap, and recreate pods via `podManagementPolicy` while keeping every `PersistentVolumeClaim` untouched — explore the full comparison, YAML manifest, and `LeaderWorkerSet` trade-offs in the **[Kubernetes 1.38 KEP-3541 StatefulSet Recreate Blueprint](/kubernetes-releases/#architectural-blueprint-kubernetes-138-kep-3541-statefulset-recreate-update-strategy)**.

<center markdown="1">

[![Kubernetes 1.38 KEP-3541 StatefulSet Recreate Update Strategy Architecture by Nubenetes](/images/nubenetes_k8s_statefulset_recreate_kep3541.svg)](/images/nubenetes_k8s_statefulset_recreate_kep3541.svg)

</center>

> **2026+ Nubenetes Architectural Blueprint — Kubernetes v1.38 ("The Lotus of the Heart", Dec 16, 2026) for Platform Engineering, AI Workloads and Shared GPUs:** `69` enhancements (`12` GA, `28` Beta, `29` Alpha) — explore `6` **GA** capabilities (**DRA** partitioning/capacity/fabric binding `KEP-4815`/`5075`/`5007`, **Pod-level resources and in-place resize** `KEP-2837`/`5419`, **Streaming Lists** `KEP-3157`, and **WebSocket streaming** `KEP-4006`) plus lab-only **Alpha** **gang-scheduled Deployments** (`KEP-6276`, `Recreate` only), **Dynamic Containers** (`KEP-5972`), and **Dynamic Ephemeral Volumes** (`KEP-6395`) in the **[Kubernetes v1.38 AI Agents and Shared GPUs Blueprint](/kubernetes-releases/#architectural-blueprint-kubernetes-v138-the-lotus-of-the-heart-for-ai-agents-and-shared-gpus-dra-gang-scheduled-deployments-in-place-resize-and-dynamic-pods)**, the **[official v1.38 release blog](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/)**, and the **[v1.38 Platform Engineering Field Guide](https://nikila.dev/devops/kubernetes-v1-38-field-guide/)**.

<center markdown="1">

[![Kubernetes v1.38 (The Lotus of the Heart) for AI Agents and Shared GPUs by Nubenetes](/images/nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg)](/images/nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg)

</center>

> **2026+ Nubenetes Architectural Blueprint — Kubernetes 1.35+ `cgroup v2` Gate and In-Place Pod Resize GA (`KEP-1287`):** Upstream `v1.35` pairs zero-restart **[In-Place Pod Resize GA](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)** with **`failCgroupV1: true`** by default (*managed providers may differ*). Run `stat -fc %T /sys/fs/cgroup` on every node pool before upgrading, upgrade older JVMs past `8u372` / `11.0.16`, and set `resizePolicy: RestartContainer` for JVM `memory`. Explore the **[full Two Doors blueprint &amp; YAML](/kubernetes-releases/#architectural-blueprint-kubernetes-135-cgroup-v2-gate-and-in-place-pod-resize-ga-two-doors-node-pool-preflight-and-jvm-gotchas)** and **[official `cgroup v2` docs](https://kubernetes.io/docs/concepts/architecture/cgroups/)**.

<center markdown="1">

[![Kubernetes 1.35+ cgroup v2 Gate and In-Place Pod Resize GA — Two Doors, Node-Pool Preflight and JVM Gotchas by Nubenetes](/images/nubenetes_k8s_135_cgroup_v2_in_place_pod_resize_two_doors.svg)](/images/nubenetes_k8s_135_cgroup_v2_in_place_pod_resize_two_doors.svg)

</center>

## Kubernetes Operators and Controllers
  - [Kueue Release v0.14.0](https://github.com/kubernetes-sigs/kueue/releases/tag/v0.14.0) - *(Related to kubernetes-operators-controllers topic)*

- [==relnotes.k8s.io: Kubernetes Release Notes==](https://relnotes.k8s.io) **Tip: Click on "deprecation" and select "releaseVersions: 1.x**
- [oreonit.com: Kubernetes Version Support Calendar for EKS, GKE and AKS](https://www.oreonit.com/kubernetes-version-support-calendar-eks-gke-aks/) End-of-standard-support and end-of-extended-support dates for each Kubernetes version on the three managed services.
- [sysdig.com: What’s new in Kubernetes 1.20?](https://www.sysdig.com/blog/whats-new-kubernetes-1-20)
- [magalix: What You Should Know about Kubernetes 1.20](https://www.magalix.com/blog/what-you-should-know-about-kubernetes-1.20)
- [zdnet.com: Kubernetes dropping Docker is not that big of a deal](https://www.zdnet.com/article/kubernetes-dropping-docker-is-not-that-big-of-a-deal) Chill, people. Your Docker skills haven't suddenly become useless. Here's what's really going on.
- [thenewstack.io: Kubernetes 1.20 Lands with 44 Enhancements](https://thenewstack.io/kubernetes-1-20-lands-with-44-enhancements)
- [thenewstack.io: Kubernetes 1.20 Enhances the Operator Experience and Brings New Features to the Container Runtime](https://thenewstack.io/kubernetes-1-20-enhances-the-operator-experience-and-brings-new-features-to-the-container-runtime)
- [openshift.com: Kubernetes is Removing Docker Support, Kubernetes is Not Removing Docker Support](https://www.redhat.com/en/blog/kubernetes-is-removing-docker-support-kubernetes-is-not-removing-docker-support)
- [devopscube.com: Kubernetes v1.21 Released: Here is What you should know](https://devopscube.com/kubernetes-v1-21-released)
- [thenewstack.io: Kubernetes 1.21 Brings a New Memory Manager, More Flexible Scheduling](https://thenewstack.io/kubernetes-1-21-brings-a-new-memory-manager-more-flexible-scheduling)
- [kubernetes.io: kubernetes 1.21: CronJob Reaches GA](https://kubernetes.io/blog/2021/04/09/kubernetes-release-1.21-cronjob-ga)
- [kubernetes.io: Kubernetes 1.21: Power to the Community](https://kubernetes.io/blog/2021/04/08/kubernetes-1-21-release-announcement)
- [devclass.com: Kubernetes 1.21 unloads pod security, adds dual IPv4/IPv6 networking, and shuts down gracefully](https://www.devclass.com/containers/2021/04/09/kubernetes-121-unloads-pod-security-adds-dual-ipv4/ipv6-networking-and-shuts-down-gracefully/1623619)
- [kubernetes.io: Introducing Suspended Jobs in Kubernetes 1.21](https://kubernetes.io/blog/2021/04/12/introducing-suspended-jobs)
- [analyticsindiamag.com: Kubernetes v1.21 Released: Major Updates & Latest Features](https://analyticsindiamag.com/ai-trends/kubernetes-v1-21-released-major-updates-latest-features)
- [openshift.com: Kubernetes 1.21 Grows Innovative New Features](https://www.redhat.com/en/blog/kubernetes-1.21-grows-innovative-new-features)
- [Kubernetes v1.16 API deprecation testing](https://gist.github.com/jimangel/0014770713cdca8b363816930ef2520f) Examples of how to test the impact of the v1.16 API deprecations and ways to debug early!
- [kubernetes.io: Kubernetes 1.21: Metrics Stability hits GA](https://kubernetes.io/blog/2021/04/23/kubernetes-release-1.21-metrics-stability-ga)
- [sysdig.com: Kubernetes 1.22 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-22-whats-new)
- [kubernetes.io: Kubernetes API and Feature Removals In 1.22: Here’s What You Need To Know](https://kubernetes.io/blog/2021/07/14/upcoming-changes-in-kubernetes-1-22) In this version, multiple beta APIs will be *removed.* Not deprecated, removed. Specifically, the following:
    - Ingress
    - CustomResourceDefinition
    - ValidatingWebhookConfiguration
    - MutatingWebhookConfiguration
    - CertificateSigningRequest
    - etc
- [kubernetes.io: Kubernetes 1.22: Reaching New Peaks](https://kubernetes.io/blog/2021/08/04/kubernetes-1-22-release-announcement) Kubernetes' default backend storage, etcd, has a new release: 3.5.0. The new release comes with improvements to the security, performance, monitoring, and developer experience.
- [thenewstack.io: Less Is More with Kubernetes 1.22](https://thenewstack.io/less-is-more-with-kubernetes-1-22)
- [acloudguru.com: What’s new with Kubernetes 1.22?](https://www.pluralsight.com/resources/blog/cloud/whats-new-with-kubernetes-1-22)
- [kubernetes.io: Graceful Node Shutdown Goes Beta](https://kubernetes.io/blog/2021/04/21/graceful-node-shutdown-beta)
- [kubernetes.io: Kubernetes Memory Manager moves to beta](https://kubernetes.io/blog/2021/08/11/kubernetes-1-22-feature-memory-manager-moves-to-beta)
- [kubernetes.io: Dockershim removal is coming. Are you ready?](https://kubernetes.io/blog/2021/11/12/are-you-ready-for-dockershim-removal)
- [medium: Kubernetes v1.22 ends Cloud Provider LoadBalancer lock-in](https://medium.com/thermokline/kubernetes-v1-22-ends-cloud-provider-loadbalancer-lock-in-80ed7907695e) Users of Cloud Provider provisioned Kubernetes have been locked into using the Cloud providers LoadBalancers for external access to their applications. This changed in v1.22, a new feature called LoadBalancer class allows 3rd party solutions to selected as an alternative to the default Cloud LoadBalancer.
- [sysdig.com: Kubernetes 1.23 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-23-whats-new)
- [armosec.io: Kubernetes version 1.23 is out – everything you should know](https://www.armosec.io/blog/kubernetes-version-1-23-is-out-everything-you-should-know)
- [thenewstack.io: Kubernetes 1.23: Dual Stack IPv4/IPv6, CronJobs, Ephemeral Volumes](https://thenewstack.io/kubernetes-1-23-dual-stack-ipv4-ipv6-cronjobs-ephemeral-volumes)
- [blog.aquasec.com: Kubernetes Version 1.23: What’s New for Security?](https://blog.aquasec.com/kubernetes-version-1.23-security-features)
- [kubernetes.io: Kubernetes 1.23: The Next Frontier](https://kubernetes.io/blog/2021/12/07/kubernetes-1-23-release-announcement)
- [infoq.com: Kubernetes Proceeding with Deprecation of Dockershim in Upcoming 1.24 Release](https://www.infoq.com/news/2022/01/kubernetes-dockershim-removal)
- [==blog.runx.dev: Will That Kubernetes v1.22 Upgrade Break My Application?==](https://blog.runx.dev/will-that-kubernetes-v1-22-upgrade-break-my-application-cc339dc2e2c7?gi=b309b20fd1f7)
- Concerned about the Dockershim removal in the upcoming Kubernetes 1.24 release? We've updated the faq with additional info, migration guide links and more: http://k8s.io/dockershim
- [kubernetes.io: Updated: Dockershim Removal FAQ](https://kubernetes.io/blog/2022/02/17/dockershim-faq)
- [==kubernetes.io: Kubernetes Release Cadence Change: Here’s What You Need To Know==](https://kubernetes.io/blog/2021/07/20/new-kubernetes-release-cadence)
- [aws.amazon.com: Amazon EKS now supports Kubernetes 1.22](https://aws.amazon.com/blogs/containers/amazon-eks-now-supports-kubernetes-1-22)
- [blog.aquasec.com: Kubernetes Version 1.23: What's New for Security?](https://blog.aquasec.com/kubernetes-version-1.23-security-features)
- [sysdig.com: Kubernetes 1.24 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-24-whats-new)
- [inder-devops.medium.com: It’s Time to Migrate your Container Runtime, Kubernetes 1.24 is coming](https://inders-ai.medium.com/its-time-to-migrate-your-container-runtime-kubernetes-1-24-is-coming-f0c0b6b9bb90) you'll learn the terminology and tooling around container runtimes. By the end, you'll have a better idea of what a container runtime is, how the container landscape has evolved over time, and how we got to where we are today.
- [kubernetes.io: Kubernetes Removals and Major Changes In 1.25](https://kubernetes.io/blog/2022/08/04/upcoming-changes-in-kubernetes-1-25)
- [sysdig.com: Kubernetes 1.25 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-25-whats-new)
- [kubernetes.io: Kubernetes v1.25: Combiner](https://kubernetes.io/blog/2022/08/23/kubernetes-v1-25-release) Announcing the release of Kubernetes v1.25! 🚀 This release includes a total of 40 enhancements. 15 of those are entering Alpha, 10 are graduating to Beta, and 13 are graduating to Stable. We also have two features being deprecated or removed.
- [kubernetes.io: PodSecurityPolicy: The Historical Context 🌟](https://kubernetes.io/blog/2022/08/23/podsecuritypolicy-the-historical-context) PodSecurityPolicy (PSP) admission controller has been removed as of Kubernetes v1.25. This blog shares some historical context and why it has been replaced by Pod Security admission control.
- [macchaffee.com: The Fumbled Deprecation of PodSecurityPolicies](https://www.macchaffee.com/blog/2022/psp-deprecation) why PodSecurityPolicies never made it as a GA feature, why they had to be replaced and what you should consider going forward.
- [kubernetes.io: registry.k8s.io: faster, cheaper and Generally Available (GA)](https://kubernetes.io/blog/2022/11/28/registry-k8s-io-faster-cheaper-ga) Starting with Kubernetes 1.25, our container image registry has changed from k8s.gcr.io to [registry.k8s.io](https://github.com/kubernetes/registry.k8s.io). This new registry spreads the load across multiple Cloud Providers & Regions, functioning as a sort of content delivery network (CDN) for Kubernetes container images. This change reduces the project’s reliance on a single entity and provides a faster download experience for a large number of users.
- [sysdig.com: Kubernetes 1.26 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-26-whats-new)
- [armosec.io: Kubernetes Version 1.26: Everything You Should Know](https://www.armosec.io/blog/kubernetes-1-26-everything-you-should-know)
- [kubernetes.io: Kubernetes 1.26: Non-Graceful Node Shutdown Moves to Beta](https://kubernetes.io/blog/2022/12/16/kubernetes-1-26-non-graceful-node-shutdown-beta)
- [kubernetes.io: Kubernetes 1.26: Support for Passing Pod fsGroup to CSI Drivers At Mount Time](https://kubernetes.io/blog/2022/12/23/kubernetes-12-06-fsgroup-on-mount)
- [kubernetes.io: Kubernetes 1.26: Pod Scheduling Readiness](https://kubernetes.io/blog/2022/12/26/pod-scheduling-readiness-alpha) Very interesting use case dealing with ResourceQuota; if a new Pod exceeds the CPU quota, it gets rejected. Now you can avoid this and build your queue or scale on demand using scheduling gates.
- [kubernetes.io: Kubernetes v1.26: CPUManager goes GA](https://kubernetes.io/blog/2022/12/27/cpumanager-ga)
- [itnext.io: Unleashing the Power of Kubernetes 1.26: Exploring the New ValidatingAdmissionPolicy Feature with CEL](https://itnext.io/unleashing-the-power-of-kubernetes-1-26-56979ee667fd?gi=c614fbfd16ca)
- [kubernetes.io: Kubernetes 1.26: Job Tracking, to Support Massively Parallel Batch Workloads, Is Generally Available](https://kubernetes.io/blog/2022/12/29/scalable-job-tracking-ga) After multiple iterations and scale verifications, Kubernetes switched to a new Job Controller. Paired with the Indexed completion mode, the Job controller can handle massively parallel batch jobs, supporting up to 100k concurrent Pods.
- [alexandrev.medium.com: Kubernetes Autoscaling 1.26: A Game-Changer for KEDA Users?](https://alexandrev.medium.com/kubernetes-autoscaling-1-26-a-game-changer-for-keda-users-c718a81fb155)
- [kubernetes.io: Kubernetes v1.26: Advancements in Kubernetes Traffic Engineering](https://kubernetes.io/blog/2022/12/30/advancements-in-kubernetes-traffic-engineering) about the significant advancements in network traffic engineering in Kubernetes v1.26 (Service internal traffic policy support, EndpointSlice terminating conditions and Proxy terminating endpoints.
- [sysdig.com: Kubernetes 1.27 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-27-whats-new)
- [kubernetes.io: Kubernetes v1.27: Chill Vibes](https://kubernetes.io/blog/2023/04/11/kubernetes-v1-27-release) v1.27 is the first release that anyone can remember where we didn't receive a single exception request after the enhancements freeze. Even as the release progressed, things remained much calmer than any of us are used to. This release consist of 60 enhancements. 18 of those enhancements are entering Alpha, 29 are graduating to Beta, and 13 are graduating to Stable.
- [medium.com/@jonathan_37674: Kubernetes 1.27: Everything You Should Know | ARMO](https://medium.com/@jonathan_37674/kubernetes-1-27-everything-you-should-know-armo-236de6d77272)
- [thenewstack.io: Kubernetes 1.27 Arrives](https://thenewstack.io/kubernetes-1-27-arrives) The big change, the new image registry replacing the old one, marks a clear break between this version and the ones that have come before
- [armosec.io: Kubernetes 1.27 Release: Enhancements and Security Updates](https://www.armosec.io/blog/kubernetes-1-27-release)
- [Private Access to the AWS Management Console is generally available](https://aws.amazon.com/about-aws/whats-new/2023/05/aws-management-console-private-access)
- [kubernetes.io: Kubernetes 1.27: In-place Resource Resize for Kubernetes Pods (alpha)](https://kubernetes.io/blog/2023/05/12/in-place-pod-resize-alpha)
    - If you have deployed Kubernetes pods with CPU and/or memory resources specified, you may have noticed that changing the resource values involves restarting the pod. This has been a disruptive operation for running workloads... until now.
    - In Kubernetes v1.27, we have added a new alpha feature that allows users to resize CPU/memory resources allocated to pods without restarting the containers.
- [thenewstack.io: Kubernetes 1.28 Accommodates the Service Mesh, Sudden Outages](https://thenewstack.io/kubernetes-1-28-accommodates-the-service-mesh-sudden-outages) This "Planternetes" release can keep service mesh containers running when the pod goes offline. Also in the box: Better support for DNS and more allowable time between necessary upgrades.
- [levelup.gitconnected.com: Kubernetes Planternetes v1.28: Non-Graceful Node Shutdown Feature](https://levelup.gitconnected.com/kubernetes-planternetes-v1-28-non-graceful-node-shutdown-feature-8608d5073519?gi=86add002e04e) If a node shuts down unexpectedly or ends up in a non-recoverable state (perhaps due to hardware failure or unresponsive OS), Kubernetes allows you to clean up afterward and allow stateful workloads to restart on a different node.
  - **(2026)** [Kubernetes v1.37: Memory QoS Graduates to Beta](https://kubernetes.io/blog/2026/09/14/kubernetes-v1-37-memory-qos-graduates-to-beta) 🌟 - Memory QoS has graduated to Beta in Kubernetes v1.37 and is now enabled by default. On Linux nodes running cgroup v2, the feature allows Kubernetes to set memory QoS parameters on the cgroups of containers.
  - **(2026)** [Kubernetes v1.37: Introducing Node Lifecycle Conditions](https://kubernetes.io/blog/2026/09/09/kubernetes-v1-37-node-lifecycle-conditions) 🌟 - Kubernetes has many ways to describe what is happening on a Node. Readiness, taints, Pod state, labels, annotations. This post introduces Node Lifecycle Conditions.
  - **(2026)** [Kubernetes v1.37: Advancing Workload-Aware Scheduling](https://kubernetes.io/blog/2026/09/08/kubernetes-v1-37-advancing-workload-aware-scheduling) 🌟 - AI/ML and complex batch workloads continue to push the boundaries of Kubernetes scheduling. Details foundational advancements in v1.37.
  - **(2026)** [Kubernetes v1.37: DRA Updates](https://kubernetes.io/blog/2026/09/03/kubernetes-v1-37-dra-updates) 🌟 - Kubernetes 1.37 brings Dynamic Resource Allocation (DRA) Extended Resource support, pushing past where it started.
  - **(2026)** [Kubernetes v1.37: etcd RangeStream Cuts Memory Use on Large List Reads](https://kubernetes.io/blog/2026/09/01/kubernetes-v1-37-etcd-range-stream) 🌟 - etcd RangeStream is graduating to beta in Kubernetes v1.37, promising performance boosts for large clusters.
  - **(2026)** [Kubernetes v1.37: Garhwal](https://kubernetes.io/blog/2026/08/26/kubernetes-v1-37-release) 🌟 - Similar to previous releases, the release of Kubernetes v1.37 brings new features and improvements to the ecosystem.
  - **(2026)** [Kubernetes v1.37 Sneak Peek](https://kubernetes.io/blog/2026/07/31/kubernetes-v1-37-sneak-peek) 🌟 - As we get closer to the release date for Kubernetes v1.37, the project develops and matures, features may be deprecated, removed, or replaced.
  - **(2026)** [Kubernetes v1.36: New Metric for Route Sync in the Cloud Controller Manager](https://kubernetes.io/blog/2026/05/15/ccm-new-metric-route-sync-total) 🌟 - Deep dive into the new route_controller_route_sync_total counter metric in the Cloud Controller Manager.

## etcd Releases
  - **(2026)** [Announcing etcd v3.7.0](https://kubernetes.io/blog/2026/07/08/announcing-etcd-3.7) 🌟 - Official announcement detailing the release of etcd v3.7.0, featuring performance improvements and enhanced operational stability for Kubernetes data stores.
  - **(2026)** [Kubernetes v1.36: Mixed Version Proxy Graduates to Beta](https://kubernetes.io/blog/2026/05/15/kubernetes-1-36-feature-mixed-version-proxy-beta) 🌟 - Overview of the Mixed Version Proxy feature graduating to Beta in Kubernetes 1.36 to secure mixed-version control plane upgrades.
  - **(2026)** [Kubernetes v1.38 Sneak Peek](https://kubernetes.io/blog/2026/11/23/kubernetes-v1-38-sneak-peek) 🌟 - Official Kubernetes v1.38 Release Team preview detailing breaking removals, CRI cgroup driver discovery, mandatory WebSockets, and key KEP graduations.
  - **(2026)** [Kubernetes v1.38.0-rc.0 Release Candidate](https://github.com/kubernetes/kubernetes/releases/tag/v1.38.0-rc.0) 🌟 - First release candidate for Kubernetes v1.38 built on Go 1.27.4, featuring CRI-driven cgroup driver discovery, graduated DRA/kuberc APIs, and admission webhook metrics.
  - **(2026)** [Kubernetes v1.37.3 Patch Release](https://github.com/kubernetes/kubernetes/releases/tag/v1.37.3) 🌟 - Production patch release for Kubernetes 1.37 delivering Go 1.26.11 security updates, kubelet user-namespace ID mapping fixes, and scheduler/probe stability patches.
  - **(2026)** [Kubernetes v1.36.7 Patch Release](https://github.com/kubernetes/kubernetes/releases/tag/v1.36.7) 🌟 - Maintenance patch for Kubernetes 1.36 built with Go 1.26.11, backporting security remediations and critical kubelet, CSI, and scheduler fixes.
  - **(2026)** [Kubernetes v1.35.11 Patch Release](https://github.com/kubernetes/kubernetes/releases/tag/v1.35.11) 🌟 - Security and bug-fix patch for Kubernetes 1.35 incorporating Go 1.26.11 vulnerability patches and node, CSI, and probe regression fixes.
  - **(2026)** [Kubernetes v1.38.0-beta.0 Pre-Release](https://github.com/kubernetes/kubernetes/releases/tag/v1.38.0-beta.0) 🌟 - First beta pre-release of Kubernetes v1.38 introducing signed SLSA build provenance, runtime cgroup driver enforcement, and updated etcd 3.7.3 defaults.

## KubeVirt Releases
  - **(2026)** [KubeVirt v1.10.0 Release Changelog](https://kubevirt.io//2026/changelog-v1.10.0.html) 🌟 - Official release notes for KubeVirt v1.10.0 featuring Beta promotion of IncrementalBackup, UtilityVolumes, and NetworkDevicesWithDRA, external VM snapshots, and rolling-upgrade fixes.

## Gardener Releases
  - **(2026)** [Gardener v1.155.2 Release](https://github.com/gardener/gardener/releases/tag/v1.155.2) 🌟 - Gardener v1.155.2 patch release fixing garden cluster CA rotation token renewals, Shoot status OSC error deduplication, and in-place worker pool status updates.
  - **(2026)** [Gardener v1.153.6 Release](https://github.com/gardener/gardener/releases/tag/v1.153.6) 🌟 - Gardener v1.153.6 maintenance backport fixing Shoot status updates for pending manual in-place worker pools.
  - **(2026)** [Gardener v1.155.1](https://github.com/gardener/gardener/releases/tag/v1.155.1) 🌟 - Maintenance release of Gardener, the Kubernetes-native multi-cloud fleet orchestrator using hosted control planes.

## Talos Linux Releases
  - **(2026)** [Talos Linux v1.15.0-beta.1](https://github.com/siderolabs/talos/releases/tag/v1.15.0-beta.1) 🌟 - Beta pre-release of Talos Linux 1.15 introducing granular link-level ingress packet filtering and next-generation Kubernetes support.
  - **(2026)** [Talos Linux v1.13.13](https://github.com/siderolabs/talos/releases/tag/v1.13.13) 🌟 - Maintenance patch release for the Talos Linux 1.13 series with Linux kernel 6.18.65, Go 1.26.11, and security and stability fixes.
  - **(2026)** [Talos Linux v1.14.7](https://github.com/siderolabs/talos/releases/tag/v1.14.7) 🌟 - Latest stable production release of Talos Linux 1.14, updating Linux to 6.18.65, etcd to 3.7.4, and Flannel to 0.28.11.
