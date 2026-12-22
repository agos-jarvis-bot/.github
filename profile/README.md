<p>
<a href="https://songbird-fw.org">
<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/songbird-fw/songbird-fw/main/docs/assets/brand/readme-hero-narrow.svg">
  <img alt="Songbird: a firewall you review like code" src="https://raw.githubusercontent.com/songbird-fw/songbird-fw/main/docs/assets/brand/readme-hero.svg" width="100%">
</picture>
</a>
</p>

Songbird is an open-source network firewall for Linux. The policy is YAML in a Git repository, the data plane is eBPF on the NIC, and a change goes live the way code does: validated, reviewed, merged.

**There is no release yet.** The validator works and you can try it now. The eBPF filter runs in tests. The daemon that applies a configuration to a real machine is what we are building next ([status](https://github.com/songbird-fw/songbird-fw#status)).

[Website](https://songbird-fw.org) · [Documentation](https://docs.songbird-fw.org) · [Source](https://github.com/songbird-fw/songbird-fw)

### A rule change is a diff

```diff
   from: "internal"
   to: "untrusted"
   rules:
+    - name: "lan-web-dns"
+      source: ["grp-lan"]
+      destination: ["any"]
+      service: ["web", "dns", "ping"]
+      action: "accept"
+      nat:
+        type: "snat"
```

Each direction between two zones has one file. The first matching rule wins, and what no rule accepts is dropped. To undo a change, revert the commit.

### Where the packet goes

<p>
<a href="https://docs.songbird-fw.org/03-architecture/04-dataplane/">
<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/songbird-fw/songbird-fw/main/docs/assets/brand/readme-datapath-narrow.svg">
  <img alt="NIC, then XDP: parse, prefilter, conntrack, policy. Accepted packets continue to TC for DNAT, the kernel for routing, TC for SNAT and the outgoing NIC. Dropped packets stop in XDP and produce an event." src="https://raw.githubusercontent.com/songbird-fw/songbird-fw/main/docs/assets/brand/readme-datapath.svg" width="100%">
</picture>
</a>
</p>

### Help us get it right

- **[Break the validator.](https://github.com/songbird-fw/songbird-fw/issues/new?template=1-validator.yml)** Write a configuration that should be rejected and isn't. It becomes a test.
- **[Tell us about your NIC.](https://github.com/songbird-fw/songbird-fw/issues/new?template=2-hardware.yml)** Native XDP depends on the driver, and we can't buy every card.
- **[Argue with a decision.](https://github.com/songbird-fw/songbird-fw/issues/new?template=3-decision.yml)** Every choice is [written down with its reasons](https://docs.songbird-fw.org/04-adr/). If you run networks, you may know the case we missed.
