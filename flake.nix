{
  inputs = {
    assets.url = "github:CS100-Group37/assets";
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
    treefmt-nix = {
      url = "github:numtide/treefmt-nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs = {
    self,
    assets,
    nixpkgs,
    flake-utils,
    treefmt-nix,
  }:
    flake-utils.lib.eachDefaultSystem (
      system: let
        pkgs = import nixpkgs {inherit system;};
        inherit (pkgs) lib;
        treefmt-eval = treefmt-nix.lib.evalModule pkgs ./treefmt.nix;
      in {
        formatter = treefmt-eval.config.build.wrapper;
        packages = rec {
          default = conflicts;
          conflicts = let
            py = pkgs.python3Packages;
            inherit ((lib.importTOML ./pyproject.toml)) project;
          in
            py.buildPythonApplication {
              pname = project.name;
              inherit (project) version;
              pyproject = true;
              src = ./.;

              build-system = [py.hatchling]; # must match [build-system] in pyproject.toml
              dependencies = [py.python-dateutil];

              pythonImportsCheck = ["conflicts"];
            };

          design-pdf =
            pkgs.runCommand "design.md to pdf"
            {
              buildInputs = with pkgs; [
                typst
                pandoc
              ];
            }
            ''
              pandoc ${./DESIGN.md} \
                --pdf-engine typst \
                -V mainfont="sans-serif" \
                -o design.pdf

              mv design.pdf $out
            '';

          docs = let
            docsPython = pkgs.python3.withPackages (ps: [
              ps.pdoc
              ps.python-dateutil
            ]);
          in
            pkgs.runCommand "build docs" {nativeBuildInputs = [docsPython];} ''
              PYTHONPATH=${./src} pdoc conflicts \
                -o $out \
                --logo "/conflicts/docs/logo.png"

              cp ${assets.lib.assetsDir}/logo.png $out/logo.png
            '';
        };
        devShells = {
          default = pkgs.mkShell {
            packages = [self.packages.${system}.conflicts];
          };
          dev = pkgs.mkShell {
            packages = [
              pkgs.python3
              pkgs.uv
            ];

            shellHook = ''
              unset PYTHONPATH
              export CONFLICTS_LD_PATH="${
                lib.makeLibraryPath [
                  pkgs.stdenv.cc.cc.lib
                  pkgs.zlib
                ]
              }"
              uv() { LD_LIBRARY_PATH="$CONFLICTS_LD_PATH" command uv "$@"; }
              LD_LIBRARY_PATH="$CONFLICTS_LD_PATH" uv sync
              . .venv/bin/activate
            '';
          };
        };
      }
    );
}
