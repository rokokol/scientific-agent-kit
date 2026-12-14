{
  description = "Scientific Agent Kit: papers and critical-thinking skills, paper-search-mcp and Zotero MCP";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    zotero-mcp-upstream.url = "github:54yyyu/zotero-mcp/v0.18.0";
  };

  outputs =
    {
      self,
      nixpkgs,
      zotero-mcp-upstream,
    }:
    let
      lib = nixpkgs.lib;
      # No x86_64-darwin: the nixpkgs this flake locks refuses to evaluate for Intel Macs
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
      ];
      forAllSystems = f: lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});

    in
    {
      packages = forAllSystems (pkgs: rec {
        default = paper-search-mcp;
        paper-search-mcp = pkgs.callPackage ./nix/package.nix { };
        zotero-mcp = zotero-mcp-upstream.packages.${pkgs.stdenv.hostPlatform.system}.zotero-mcp;
      });

      homeModules.default = import ./nix/home-module.nix { inherit self; };
      # homeModules is the name the flake schema knows; homeManagerModules is what most
      # consumers still write, so both point at the same module
      homeManagerModules.default = self.homeModules.default;

      # For a consumer who reaches for pkgs rather than this flake's packages directly
      overlays.default = final: _prev: {
        inherit (self.packages.${final.stdenv.hostPlatform.system})
          paper-search-mcp
          zotero-mcp
          ;
      };

      # The pinned toolbox for check.sh, locally and in CI. A check whose tools come from
      # the registry changes behaviour with zero change in the repository
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {
          packages = with pkgs; [
            actionlint
            # The same binary the formatter output wraps with treefmt. The gate calls it
            # directly, because `nix fmt` needs the flake and a check should not
            nixfmt
            shellcheck
            shfmt
            jq
            git
            python3
            self.packages.${pkgs.stdenv.hostPlatform.system}.paper-search-mcp
          ];
        };
      });

      checks = forAllSystems (pkgs: {
        # The package builds and both entry points answer offline: `sources` lists the
        # connectors without a request, and the server's --help imports the 1.x FastMCP
        # module that mcp 2.x removed, which is the failure this package exists to avoid
        paper-search-mcp =
          pkgs.runCommand "paper-search-mcp-smoke"
            {
              nativeBuildInputs = [
                self.packages.${pkgs.stdenv.hostPlatform.system}.paper-search-mcp
                pkgs.jq
              ];
            }
            ''
              paper-search sources 2>/dev/null | tee sources.json
              jq -e '.sources | index("arxiv") != null and index("semantic") != null' sources.json >/dev/null ||
                { echo 'arxiv or semantic is missing from the source list' >&2; exit 1; }
              paper-search-mcp --help >/dev/null
              touch $out
            '';

        zotero-mcp =
          pkgs.runCommand "zotero-mcp-smoke"
            {
              nativeBuildInputs = [
                self.packages.${pkgs.stdenv.hostPlatform.system}.zotero-mcp
                pkgs.python3
              ];
              ZOTERO_NO_CLAUDE = "1";
              ZOTERO_MCP_SCHEMA_REFRESH = "0";
            }
            ''
              export HOME=$TMPDIR
              python3 ${./tests/mcp-tools.py} zotero-mcp serve --transport stdio > tools.txt
              bash ${./check-interface.sh} -d tools.txt -s '^zotero_[[:alnum:]_]+$' ${./skills/papers/references/library.md}
              touch $out
            '';

      });

      formatter = forAllSystems (pkgs: pkgs.nixfmt-tree);
    };
}
