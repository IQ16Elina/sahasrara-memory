# Security

## Model
The server is a local stdio process spawned by the harness. It opens no sockets and makes no outbound
requests. Its attack surface is the JSON it accepts and the files it writes under MEMORY_ROOT.

## Data
Everything you remember is plain text on disk. Do not store secrets, seed phrases or private keys.
Backups of MEMORY_ROOT are your responsibility.

## Reporting
Open an issue with a minimal reproduction. Please do not include real memory contents.
