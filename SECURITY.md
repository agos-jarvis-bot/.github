# Security policy

## Report a problem

Do not open a public issue. Use one of these:

- **Report a vulnerability**, on the *Security* tab of the repository. Only the maintainers see it.
- **[contact@songbird-fw.org](mailto:contact@songbird-fw.org)**, if you prefer e-mail or don't see that button.

Say what you did, what happened, and which commit you used. A packet capture, a configuration or a failing test helps most. Remove real addresses and secrets.

## What counts

- A packet that should be dropped and gets through, or a way to skip the policy.
- A configuration that opens more than it says and still validates.
- A secret that ends up in clear text in a file, a log or an event.
- Input that crashes the validator, the control plane or an eBPF program.
- A problem with songbird-fw.org or docs.songbird-fw.org.

A protection that is documented as not built yet is not a vulnerability. The [status table](https://github.com/songbird-fw/songbird-fw#status) lists what exists.

## Versions

There is no release, so fixes go to `main` only. This section will list the supported versions from 0.1 on.

## What to expect

Two people maintain Songbird part time, so we can't promise a response time. We will tell you when we have confirmed the problem and when the fix is merged, and credit you in the advisory unless you ask us not to.
