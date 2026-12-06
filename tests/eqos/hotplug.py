"""Disabled/irrelevant network events must never touch queue state."""
import os,pathlib,subprocess,tempfile
repo=pathlib.Path(__file__).resolve().parents[2]
source=(repo/'sources/full/package/custom/luci-app-eqos/root/etc/hotplug.d/iface/10-eqos').read_text()
with tempfile.TemporaryDirectory()as tmp:
    root=pathlib.Path(tmp);log=root/'calls'
    cli=root/'eqos';cli.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$TEST_EQOS_LOG"\n');cli.chmod(0o755)
    uci=root/'uci';uci.write_text('''#!/bin/sh
case "$*" in
 '-q get eqos.config.enabled') printf '%s\\n' "$TEST_ENABLED";;
 '-q get eqos.config.sw_interface') printf '%s\\n' clients;;
 '-q get eqos.config.mode') printf '%s\\n' software;;
esac
''');uci.chmod(0o755)
    script=root/'hotplug';script.write_text(source.replace('/etc/init.d/eqos',str(cli)))
    env={**os.environ,'PATH':str(root)+':'+os.environ['PATH'],'TEST_EQOS_LOG':str(log),'ACTION':'ifup','INTERFACE':'clients','DEVICE':'br-test'}
    subprocess.run(['sh',str(script)],env={**env,'TEST_ENABLED':'0'},check=True);assert not log.exists()
    subprocess.run(['sh',str(script)],env={**env,'TEST_ENABLED':'1','INTERFACE':'unrelated','DEVICE':'other'},check=True);assert not log.exists()
    subprocess.run(['sh',str(script)],env={**env,'TEST_ENABLED':'1'},check=True);assert log.read_text()=='reload\n'
print('PASS: disabled and unrelated hotplug events do not touch queues; selected enabled interface reloads')
