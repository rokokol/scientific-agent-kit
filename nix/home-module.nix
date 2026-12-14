{ self }:
{
  config,
  lib,
  options,
  pkgs,
  ...
}:

# Home Manager module: puts paper-search and paper-search-mcp on the user's PATH and, when
# asked, points them at an env file with the API keys. The keys themselves never enter the
# module: the file is produced by whatever secret store the consumer runs
let
  cfg = config.programs.papers;
  skillPath =
    name:
    builtins.path {
      inherit name;
      path = ../skills + "/${name}";
      filter = path: _: baseNameOf path != "__pycache__" && !(lib.hasSuffix ".pyc" path);
    };
  flakePackages = self.packages.${pkgs.stdenv.hostPlatform.system};
in
{
  options.programs.papers = {
    enable = lib.mkEnableOption "paper-search-mcp, the paper search server and CLI behind the papers skill";

    package = lib.mkOption {
      type = lib.types.package;
      default = flakePackages.paper-search-mcp;
      defaultText = lib.literalExpression "scientific-agent-kit.packages.\${system}.paper-search-mcp";
      description = "The paper-search-mcp package to install";
    };

    skills = {
      papers.enable = lib.mkEnableOption "the papers skill in enabledSkills";
      critical-thinking.enable = lib.mkEnableOption "the critical-thinking skill in enabledSkills";
    };

    enabledSkills = lib.mkOption {
      type = lib.types.attrsOf lib.types.path;
      readOnly = true;
      default = lib.filterAttrs (name: _: cfg.skills.${name}.enable) {
        papers = cfg.skill;
        critical-thinking = skillPath "critical-thinking";
      };
      defaultText = lib.literalMD "The skill directories selected by `programs.papers.skills`";
      description = "Skill directories by name. Your agent configuration decides where to install them";
    };

    skill = lib.mkOption {
      type = lib.types.path;
      readOnly = true;
      default = skillPath "papers";
      defaultText = lib.literalMD "`skills/papers` of this flake";
      description = "The skill's directory, for a module that hands skills to agents";
    };

    envFile = lib.mkOption {
      type = lib.types.nullOr lib.types.str;
      default = null;
      example = "/run/secrets/rendered/paper-search.env";
      description = "Path of a KEY=value file with the optional API keys, exported as PAPER_SEARCH_MCP_ENV_FILE so both binaries read it before falling back to ~/.config/paper-search-mcp/.env";
    };

    zotero = {
      enable = lib.mkEnableOption "the Zotero MCP server for library access";

      package = lib.mkOption {
        type = lib.types.package;
        default = flakePackages.zotero-mcp;
        defaultText = lib.literalExpression "scientific-agent-kit.packages.\${system}.zotero-mcp";
        description = "The Zotero MCP package to install";
      };

      toolsets = lib.mkOption {
        type = lib.types.nullOr lib.types.str;
        default = null;
        example = "default,duplicates";
        description = "Value of ZOTERO_MCP_TOOLSETS for the registered server. Null leaves the setting to the server environment and configuration";
      };
    };
  };

  config = lib.mkIf (cfg.enable || cfg.zotero.enable) {
    home.packages =
      lib.optional cfg.enable cfg.package ++ lib.optional cfg.zotero.enable cfg.zotero.package;
    home.sessionVariables = lib.mkIf (cfg.enable && cfg.envFile != null) {
      PAPER_SEARCH_MCP_ENV_FILE = cfg.envFile;
    };
    # Home Manager's shared MCP list, which every agent with an MCP integration reads. An agent
    # starts the server without a login shell, so the env file is named here as well. A Home
    # Manager without the list gets nothing, and the server is registered by hand there
    programs = lib.optionalAttrs (options.programs ? mcp) {
      mcp.servers.paper-search = lib.mkIf cfg.enable {
        command = lib.getExe' cfg.package "paper-search-mcp";
        env = lib.optionalAttrs (cfg.envFile != null) {
          PAPER_SEARCH_MCP_ENV_FILE = cfg.envFile;
        };
      };
      mcp.servers.zotero = lib.mkIf cfg.zotero.enable {
        command = lib.getExe' cfg.zotero.package "zotero-mcp";
        args = [
          "serve"
          "--transport"
          "stdio"
        ];
        env = {
          ZOTERO_NO_CLAUDE = "1";
        }
        // lib.optionalAttrs (cfg.zotero.toolsets != null) {
          ZOTERO_MCP_TOOLSETS = cfg.zotero.toolsets;
        };
      };
    };
  };
}
