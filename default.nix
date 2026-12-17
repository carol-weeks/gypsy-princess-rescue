{ pkgs ? import <nixpkgs> {} }:
let
  python = pkgs.python3.withPackages (ps: [ ps.pygobject3 ]);
in
pkgs.stdenvNoCC.mkDerivation {
  pname = "gypsy-princess-rescue";
  version = "3.3.1";
  src = builtins.path {
    path = ./.;
    name = "gypsy-princess-rescue-src";
    filter = p: t: !(builtins.elem (baseNameOf p) [ "result" ".git" "build" "__pycache__" "tools" ]);
  };
  nativeBuildInputs = [ pkgs.makeWrapper pkgs.wrapGAppsHook3 pkgs.gobject-introspection ];
  buildInputs = [
    pkgs.gtk3
    pkgs.gst_all_1.gstreamer pkgs.gst_all_1.gst-plugins-base pkgs.gst_all_1.gst-plugins-good
  ];
  dontWrapGApps = true;
  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/gypsy-princess-rescue $out/bin
    cp realm_game.py minigames.py profiles.py $out/share/gypsy-princess-rescue/
    mkdir -p $out/share/gypsy-princess-rescue/www
    cp www/manual.js www/storybook.js www/fairytale.js www/look.js $out/share/gypsy-princess-rescue/www/
    cp -r assets $out/share/gypsy-princess-rescue/
    runHook postInstall
  '';
  # Wrap after the GTK hook has collected every typelib, schema and plugin path,
  # so the game starts the same way from the desktop, a terminal or a test.
  postFixup = ''
    makeWrapper ${python}/bin/python3 $out/bin/gypsy-princess-rescue \
      "''${gappsWrapperArgs[@]}" \
      --add-flags $out/share/gypsy-princess-rescue/realm_game.py \
      --suffix PATH : ${pkgs.speechd}/bin
  '';
}
