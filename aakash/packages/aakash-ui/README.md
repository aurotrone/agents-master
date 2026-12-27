# aakash-ui

Prebuilt Aakash frontend assets for `pip install "aakash[ui]"`.

This package is produced by the Aakash release process after building
`aakash-frontend` with Vite placeholder values. It should contain the generated
`aakash_ui/dist/` directory. The Python CLI copies those assets to a writable
cache, injects local runtime values, and serves them without requiring Node or
npm on the user's machine.
