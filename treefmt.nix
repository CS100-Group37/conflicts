{
  projectRootFile = "flake.nix";

  programs.ruff-check.enable = true;
  programs.ruff-format = {
    enable = true;
  };

  # Ensure ruff-check fixes imports/lints BEFORE ruff-format formats the code
  settings.formatter.ruff-check.priority = 1;
  settings.formatter.ruff-format.priority = 2;

  programs = {
    statix.enable = true;
    alejandra.enable = true;
  };
  settings.formatter = {
    statix.priority = 2;
    alejandra.priority = 3;
  };
}
