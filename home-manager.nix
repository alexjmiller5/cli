{ config, lib, pkgs, ... }:

let
  cfg = config.programs.CHANGEME;
  toml = pkgs.formats.toml { };
in {
  options.programs.CHANGEME = {
    enable = lib.mkEnableOption "CHANGEME";
    package = lib.mkOption {
      type = lib.types.package;
      default = pkgs.callPackage ./package.nix { };
      description = "CHANGEME package to install.";
    };
    settings = lib.mkOption {
      type = toml.type;
      default = { };
      description = "Written to CHANGEME/config.toml. Never put secrets here: the Nix store is readable by everyone.";
    };
  };

  config = lib.mkIf cfg.enable {
    home.packages = [ cfg.package ];
    xdg.configFile."CHANGEME/config.toml" = lib.mkIf (cfg.settings != { }) {
      source = toml.generate "CHANGEME-config.toml" cfg.settings;
    };
  };
}
