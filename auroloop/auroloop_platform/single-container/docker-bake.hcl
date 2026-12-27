variable "NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS" {
  default = ""
}

group "default" {
  targets = ["single-container"]
}

target "backend-server-base" {
  context    = "."
  dockerfile = "auroloop_platform/backend/Dockerfile"
  target     = "server-base"
}

target "backend-server" {
  context    = "."
  dockerfile = "auroloop_platform/backend/Dockerfile"
  target     = "server"
}

target "single-container" {
  context    = "."
  dockerfile = "auroloop_platform/single-container/Dockerfile"
  target     = "single-container"
  args = {
    NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS = NEXT_PUBLIC_FORCE_FLAG_SHOW_ORG_SETTINGS
  }
  contexts = {
    auroloop-backend-base = "target:backend-server-base"
    auroloop-backend      = "target:backend-server"
  }
  tags = ["auroloop-platform:single-container-dev"]
}
