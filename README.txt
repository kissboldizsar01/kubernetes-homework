Kubernetes homework - CPAWUC - explanations (task section 7.3)

What is the role of a Deployment?
  A Deployment describes the desired state of a stateless application: the
  container image, the number of replicas, resources, probes. It creates and
  manages ReplicaSets and performs rolling updates and rollbacks.

What is the role of a ReplicaSet?
  A ReplicaSet makes sure that the requested number of identical Pods is
  running. If a Pod is deleted or fails, the ReplicaSet creates a new one.
  A Deployment creates a new ReplicaSet for each new Pod template (e.g. a new
  image) and scales the old one down during a rolling update.

What is the role of a Service?
  A Service gives a set of Pods a stable name and virtual IP and load-balances
  traffic between the ready Pods selected by its label selector. Nginx and the
  load generator therefore reach the backend through "python-backend:8090"
  regardless of how many Pods exist or what their IPs are.

Why does deleting a Pod not permanently break the application?
  The ReplicaSet notices that fewer Pods exist than desired and immediately
  starts a replacement (in our test it was Ready in about 7 seconds). In the
  meantime the Service sends traffic only to the remaining ready Pods, so the
  backend stays available. (The Nginx frontend has one replica, so it was
  unreachable for about 3 seconds while its Pod was replaced.)

What happens to the HPA replica count when a Python Pod is deleted?
  Nothing: the HPA decides the replica count from the CPU utilisation, not from
  the number of existing Pods. The replica count stayed at 2; the ReplicaSet
  recreated the deleted Pod to reach that count again.
