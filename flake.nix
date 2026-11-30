{
  inputs = {
    assets.url = "github:CS100-Group37/assets";
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs =
    {
      self,
      assets,
      nixpkgs,
      flake-utils,
    }:
    flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = import nixpkgs { inherit system; };
        inherit (pkgs) lib;
      in
      {
        packages.conflicts =
          let

            py = pkgs.python3Packages;
            project = (lib.importTOML ./pyproject.toml).project;
          in
          py.buildPythonApplication {
            pname = project.name;
            inherit (project) version;
            pyproject = true;
            src = ./.;

            build-system = [ py.hatchling ]; # must match [build-system] in pyproject.toml
            dependencies = [ py.python-dateutil ];

            pythonImportsCheck = [ "conflicts" ];
          };
        devShells.default = pkgs.mkShell {
          packages = [ self.packages.${system}.conflicts ];
        };
        devShells.dev = pkgs.mkShell {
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
        packages.docs =
          let
            docsPython = pkgs.python3.withPackages (ps: [
              ps.pdoc
              ps.python-dateutil
            ]);
          in
          pkgs.runCommand "build docs" { nativeBuildInputs = [ docsPython ]; } ''
            PYTHONPATH=${./src} pdoc conflicts \
              -o $out \
              --logo "/conflicts/docs/logo.png"

            cp ${assets.lib.assetsDir}/logo.png $out/logo.png
          '';
        packages.design-pdf =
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
      }
    );
}
