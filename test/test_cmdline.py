from io import StringIO
import sys
import pytest
import tuxmake.cmdline
from tuxmake.cmdline import CommandLine
from tuxmake.cmdline import BashCompletion
from tuxmake.cmdline import main
from tuxmake.build import Build


@pytest.fixture
def cmdline():
    return CommandLine()


class TestCommandLine:
    def test_tuxmake(self, cmdline):
        assert cmdline.reproduce(Build())[0] == "tuxmake"

    def test_target_arch(self, cmdline):
        cmd = cmdline.reproduce(Build(target_arch="arm64"))
        assert "--target-arch=arm64" in cmd

    def test_runtime(self, cmdline):
        cmd = cmdline.reproduce(Build(runtime="docker"))
        assert "--runtime=docker" in cmd

    def test_image(self, mocker, cmdline):
        mocker.patch("tuxmake.runtime.DockerRuntime.get_image", return_value="myimage")
        cmd = cmdline.reproduce(Build(runtime="docker"))
        assert "--image=myimage" in cmd

    def test_targets(self, cmdline):
        cmd = cmdline.reproduce(Build(targets=["config", "kernel"]))
        assert cmd[-1] == "kernel"

    def test_make_variables(self, cmdline):
        cmd = cmdline.reproduce(
            Build(targets=["config"], make_variables={"FOO": "BAR"})
        )
        assert cmd[-2:] == ["FOO=BAR", "config"]

    @pytest.mark.parametrize(
        "option",
        ["jobs", "output-dir", "build-dir", "download-all-korg-gcc-toolchains"],
    )
    def test_ignore(self, cmdline, option):
        build = Build()
        cmd = cmdline.reproduce(build)
        opt = [o for o in cmd if o.startswith(f"--{option}")]
        assert opt == []

    def test_environment(self, cmdline):
        build = Build(environment={"FOO": "BAR"})
        cmd = cmdline.reproduce(build)
        assert "--environment=FOO=BAR" in cmd

    @pytest.mark.parametrize("var", ["KCFLAGS", "KAFLAGS", "KRUSTFLAGS"])
    def test_environment_without_local_prefix_map(self, cmdline, var):
        build = Build()
        cmd = cmdline.reproduce(build)
        assert [o for o in cmd if o.startswith(f"--environment={var}=")] == []

    def test_environment_with_kcflags_from_the_user(self, cmdline):
        build = Build(environment={"KCFLAGS": "-Werror"})
        cmd = cmdline.reproduce(build)
        assert "--environment=KCFLAGS=-Werror" in cmd

    def test_kconfig_add(self, cmdline):
        build = Build(kconfig_add=["foo.config", "bar.config"])
        cmd = cmdline.reproduce(build)
        assert "--kconfig-add=foo.config" in cmd
        assert "--kconfig-add=bar.config" in cmd

    def test_kconfig_check_default_is_left_out(self, cmdline):
        cmd = cmdline.reproduce(Build())
        assert [o for o in cmd if o.startswith("--kconfig-check")] == []

    def test_kconfig_check(self, cmdline):
        cmd = cmdline.reproduce(Build(kconfig_check="error"))
        assert "--kconfig-check=error" in cmd

    def test_make_target(self, cmdline):
        build = Build(targets=[], make_target=["drivers/mmc/"])
        cmd = cmdline.reproduce(build)
        assert "--make-target=drivers/mmc/" in cmd
        assert "make:drivers/mmc/" not in cmd

    def test_debug(self, cmdline):
        cmd = cmdline.reproduce(Build(debug=True))
        assert "--debug" in cmd

    def test_no_check_environment(self, cmdline):
        cmd = cmdline.reproduce(Build(debug=True))
        assert "--check-environment" not in cmd


class TestBashCompletion:
    def test_basic(self):
        stream = StringIO()
        completion = BashCompletion()
        completion.emit(stream)
        output = stream.getvalue()
        assert "complete -o bashdefault -o default -F _tuxmake tuxmake" in output

    def test_main(self, monkeypatch, mocker):
        emit = mocker.patch("tuxmake.cmdline.BashCompletion.emit")
        monkeypatch.setattr(tuxmake.cmdline, "__name__", "__main__")
        monkeypatch.setattr(sys, "argv", ["", "bash_completion"])
        main()
        emit.assert_called()
