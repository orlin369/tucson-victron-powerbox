# Shelly scripts

- Name scripts with the `.shelly.js` suffix.
- Use only managed Virtual Components (VCs). Declare each VC under `vc` in the owning script's `@meta` block and use `Script.getVcHandle(role)` with a stable role name.
- Never create VCs through manual setup or runtime RPC. Never hard-code component IDs. If managed VCs are unavailable, report the incompatibility without falling back to unmanaged VCs.
- Verify these rules when creating or editing scripts. Scripts that need no VCs can omit the declaration.

[Managed Virtual Components documentation](https://shelly-api-docs.shelly.cloud/gen2/Scripts/APIs/Virtual/)

## Script layout

Follow the [main Shelly examples repository](https://github.com/ALLTERCO/shelly-script-examples/blob/main/AGENTS.md) when writing standalone scripts. Use its managed VC pattern with a single-line `/* @meta {...} */` first (1024 characters maximum), standard and detailed documentation headers, CONFIG, state, helpers, main logic, event handlers, and a final `init();` entry point. Validate the managed metadata and test startup and live edits.
