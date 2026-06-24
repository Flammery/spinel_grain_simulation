# Abaqus environment audit

Audit date: 2026-06-24 (Asia/Hong_Kong)

## Scope and evidence

This audit records only commands actually run in the current workspace. The
project has not yet generated a physical model or submitted a solver job.

## MCP capability inventory

- Abaqus-specific MCP tools exposed to this session: **none**.
- Abaqus MCP resources or resource templates: **none**.
- Abaqus entry in the available plugin/connector catalogue: **none**.
- Substitution for this task: local `abaqus` command-line launcher.

No MCP tool name or MCP execution result is assumed.

## Installed software

| Item | Observed result | Evidence |
| --- | --- | --- |
| Abaqus | 2025, sequence `2024_09_20-21.00.46 RELr427 198590` | `abaqus information=release` completed |
| Abaqus launcher | `D:\Software\Industrial Software\Mechanical engineering\Abaqus\Commands\abaqus.bat` | PowerShell `Get-Command abaqus` |
| Abaqus Python | 3.10.5, 64-bit | `abaqus python -c ...` completed |
| Ordinary Python | 3.12.7 | `python --version` |
| Host | Windows 11 x86-64, 8 CPUs, 32 GB physical memory | `abaqus information=system` |
| MPI | MS-MPI 10.1.12498.18 | `abaqus information=system` |
| C++ compiler | Not detected by Abaqus | `abaqus information=system` |
| Fortran compiler | Not detected by Abaqus | `abaqus information=system` |

## License and solver visibility

`abaqus licensing lmstat -a` found FlexNet server `27800@Flamery`, reported the
server and `ABAQUSLM` vendor daemon as up, and listed available `cae`,
`cae_nogui`, `standard`, `explicit`, and `cpus` features (9999 issued, zero in
use at query time). A CAE invocation also checked out a `cae` feature.

`abaqus licensing dslsstat` failed with `No license server available` because
`C:\ProgramData\DassaultSystemes\Licenses\DSLicSrv.txt` does not exist. This
installation is visibly using FlexNet; the DSLS failure is recorded but does
not contradict the successful FlexNet query.

Feature visibility is not equivalent to a successful solver run. Standard and
Explicit execution remain **unverified** until the first minimal jobs complete.

## Capability matrix

| Operation | Status | Evidence / next check |
| --- | --- | --- |
| Start Abaqus/CAE | Available | CAE checked out a FlexNet `cae` license; scripted smoke test recorded below |
| Run Abaqus Python | Verified | Inline command printed Python 3.10.5 |
| Create an in-memory CAE model | Verified | Corrected `scripts/audit_abaqus_environment.py` completed and wrote its success marker |
| Save CAE | Unverified | Deferred to Milestone 2 |
| Export INP | Unverified | Deferred to Milestone 2 |
| Submit Standard job | License feature visible, execution unverified | Minimal data-check/solver case in Milestone 2 |
| Submit Explicit job | License feature visible, execution unverified | Minimal data-check/solver case in Milestone 2 |
| Query job status | Unverified | Job-manager integration in Milestone 2/3 |
| Open ODB | Unverified | Requires a generated ODB |
| Extract field/history variables | Unverified | Requires a generated ODB |

## Minimal script test

Command:

```powershell
abaqus cae noGUI=scripts/audit_abaqus_environment.py
```

Initial result: **failed** after model creation because the script attempted to
read `session.kernelVersion`, which is not exposed by this Abaqus 2025 Session
object. Resolution: obtain release information from the verified
`abaqus information=release` command and remove the unnecessary Session
attribute dependency. The corrected smoke test must be rerun before this item
is marked verified.

A second diagnostic run created the model but failed while writing its marker:
Abaqus noGUI does not define `__file__` for this execution mode. The script was
corrected to use the documented project-root working-directory contract. This
failure is an audit-script compatibility issue, not a solver or CAE failure.

Final corrected result: **passed**. The command returned without an Abaqus
error, the CAE license was checked out, and `tmp/abaqus_environment_smoke.json`
contained:

```json
{
  "model_created": true,
  "model_name": "EnvironmentAuditSmokeTest",
  "python_executable": "...\\ABQcaeK.exe",
  "python_version": "3.10.5 (main, Jul 27 2024, 04:26:12) [MSC v.1934 64 bit (AMD64)]"
}
```

The temporary marker is intentionally ignored by Git.

The smoke test creates and removes an in-memory empty model. It does not save a
CAE file, generate an INP, or submit a job.

## Risks and constraints

1. Abaqus MCP is not available in this session, so local CLI behavior is the
   only verified automation path.
2. A solver feature listing is not a solver validation; no Job has run yet.
3. No supported C++ or Fortran compiler was detected. UMAT/VUMAT work is
   blocked until a compiler toolchain is installed and verified.
4. The project must remain compatible with Abaqus Python 3.10.5 even though
   developer-side tests currently run on Python 3.12.7.
5. CAE/solver/ODB capabilities must be promoted from `Unverified` only after
   preserving real command output or generated artifacts.
