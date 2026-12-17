{ lib, python3, writeShellApplication }:

writeShellApplication {
  name = "CHANGEME";
  text = ''
    exec ${lib.getExe python3} ${./scripts/CHANGEME.py} "$@"
  '';
  meta = {
    description = "CHANGEME one sentence";
    license = lib.licenses.mit;
    platforms = lib.platforms.unix;
    mainProgram = "CHANGEME";
  };
}
