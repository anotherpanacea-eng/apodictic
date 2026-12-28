### README: correct the Claude Code install and update commands

The README told Claude Code users to install `apodictic@anotherpanacea-eng-apodictic`. No marketplace has that name, so the install failed. The command is now `/plugin install apodictic@apodictic`.

The update steps refreshed the marketplace listing but left the installed plugin on its old version. They now include `claude plugin update apodictic@apodictic`.

The README also says that in Claude Code every command carries the plugin's name, as in `/apodictic:start`.
