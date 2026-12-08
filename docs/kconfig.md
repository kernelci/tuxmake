# Kernel Configuration

Both the [command line](cli.md) and the [Python API](python.md) have two
arguments for configuration: `--kconfig`/`kconfig` and
`--kconfig-add`/`kconfig_add`.

**kconfig** can only be specified once, and specifies the *main kernel
configuration*. It can be specified in three different ways:

- a named configuration target (`defconfig`, etc);
- a path to a config file on the local filesystem;
- a (relative) path to a config file in the source tree;
- a URL to a config file, in which case TuxMake will download it.

**kconfig_add** specifies extra configuration to apply on top of the main
configuration specified by *kconfig*. It can be specified in the following
ways:

- an in-tree configuration target (e.g. `kvm_guest.config`);
- an explicit make target (`make:targetname`); TuxMake will call `make
  targetname` during the configuration step (e.g. `make:kselftest-merge` will
  cause `make kselftest-merge` to be called).
- an explicit *interactive* make target (`imake:targetname`); like
  `make:targetname`, but runs interactively (i.e. you can interact with it with
  the keyboard). Use for interactive targets such as `menuconfig`.
- a path to a config file on the local filesystem;
- a URL to a config file, in which case TuxMake will download it;
- a config fragment matching one of these:
    - `CONFIG_*=<value>`

  `<value>` can be `y`, `m`, `n`, a number, a hex value, or a string.
  TuxMake only checks the format. The value is passed to kconfig
  (`merge_config.sh` and `make olddefconfig`), which decides what to do
  with it.
    - `# CONFIG_* is not set`

`kconfig_add` can be specified multiple times. Any in-tree configuration target
and explicit make targets will be built with `make`, and then all of the others
will be saved to a local file in the order they were passed. They will be then
merged on top of the existing configuration by calling
`scripts/kconfig/merge_config.sh` and `make olddefconfig`.

## Checking the final configuration

kconfig drops an option without an error when a dependency is not met, or
when the option does not exist in the kernel. TuxMake checks for this.

After `make olddefconfig`, TuxMake compares each option from the merged
`kconfig_add` fragments with the final `.config`. By default, a different
value only gives a warning. TuxMake logs a `W:` line, the `config` target
gets the status `WARNING`, and the kernel is still built:

```
W: CONFIG_PREEMPT_RT: requested y, got n
```

With `--kconfig-check=error`/`kconfig_check="error"`, the `config` target
fails instead, and the log line starts with `E:`. Use
`--kconfig-check=none`/`kconfig_check="none"` to skip the check.

An option that is missing from `.config` counts as `n`, the same as
`# CONFIG_* is not set`. A requested `m` that ends up as `y` is fine, because
the option is still enabled. If more than one fragment sets the same option,
the last one wins.

Not checked: the main kconfig, in-tree configuration targets and make targets.
