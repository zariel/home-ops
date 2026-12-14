# Access attachments over VXLAN

Multus gives each workload a macvlan interface on its Katl-managed VXLAN
parent. Each node points only to VyOS at `10.254.254.1:4789`, using its
existing transit address (`10.254.1.1`, `10.254.1.3`, or `10.254.1.5`).
VNI equals the physical VLAN ID times 100 plus the node index. VyOS bridges
the three distinct spoke interfaces to the corresponding physical VLAN.

| Attachment in `kube-system` | Host parent | Workload | Gateway |
| --- | --- | --- | --- |
| `iot-vxlan` | `vx40` | Home Assistant | `10.1.3.1`, `fd74:f571:d3bd:40::1` |
| `thread-infra-vxlan` | `vx1100` | OTBR | `fd74:f571:d3bd:1060::1` |
| `matter-controllers-vxlan` | `vx1101` | Matter.js | `fd74:f571:d3bd:1061::1` |

The unnumbered VXLAN parents and workload interfaces use a 1500-byte MTU.
The routed fabric must carry 1550-byte outer IPv4 packets without
fragmentation. The primary Cilium attachments still carry cluster traffic.
The IPv6-only Matter and OTBR attachments add an explicit IPv6 default
route through VyOS.

Allocate addresses in NetBox and specify each one with its prefix length
in the workload's Multus annotation. Keep OTBR and Matter.js on `net1`
and Home Assistant on `iot0`. Static IPAM does not coordinate allocations.
Keep the singleton rollout strategies so a replacement pod cannot use the
same address or MAC concurrently.

VyOS accepts only /64 RIOs on `br1100` from OTBR's MAC
`0a:92:17:bd:44:6e` and link-local address `fe80::892:17ff:febd:446e`.
The OMR prefix is `fd42:dfb5:24e4:1::/64`. The filtered mDNS reflector
connects the trusted, IoT, OTBR and controller networks. Verify discovery,
device access and the learned route when adjusting that path.

## Verify a rollout

1. Check the three VXLAN interfaces and their VNI, local and remote addresses
   on every node. Verify the three corresponding VyOS bridge ports and the
   physical VLAN port on each network.
2. Use temporary attachments to check neighbor discovery, 1500-byte traffic
   to VyOS, and traffic between pods on distinct spokes. Reconcile
   `multus-networks` before any consuming workload.
3. Move one workload at a time. Check pod network status and the learned
   address on the expected gateway VXLAN port. Verify the OTBR
   `proto ra` OMR route through `br1100`, Matter device availability and
   Home Assistant reachability to the physical IoT network.
4. Remove node-facing access VLAN memberships after all workloads and
   probes pass. Preserve the gateway LAG's VLANs and the existing per-node
   native transit VLANs, routed VEs and PXE paths.

To roll back a workload to its physical attachment, restore the node-facing
VLAN membership, Katl VLAN parent and Cilium tag allowance before restoring
the previous NetworkAttachmentDefinition and pod reference. The physical
and VXLAN paths can coexist on VyOS while workloads move.
