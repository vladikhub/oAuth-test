#!/bin/sh

DIR="$(dirname "$(readlink -f "$0")")"
VERSION=$(awk -F' = ' '/^version/ { gsub(/"/, "", $2); print $2 }' ${DIR}/../pyproject.toml)

build_factory() {
  build_image
  push_temp_image_into_registry
}

push_factory() {
  pull_temp_image_from_registry
  tag_images
  push_images
  delete_images
  delete_temp_image_on_runner
}

# Build image and temp moving in registry.
# ----------------------------------------
build_image() {
  echo "Building ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME} (${CI_COMMIT_BRANCH}) at ${CI_COMMIT_SHORT_SHA}"

  docker build \
    --build-arg UV_INDEX_S3_USERNAME=${UV_INDEX_S3_USERNAME} \
    --build-arg UV_INDEX_S3_PASSWORD=${UV_INDEX_S3_PASSWORD} \
    -t ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA} \
    -f ${DIR}/Dockerfile ${DIR}/..
}

push_temp_image_into_registry() {
  echo "Pushing Temp Image ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME} (${CI_COMMIT_BRANCH}) at ${CI_COMMIT_SHORT_SHA}"
  docker push ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA}
  docker rmi ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA}
}

pull_temp_image_from_registry() {
  echo "Pulling ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME} (${CI_COMMIT_BRANCH}) at ${CI_COMMIT_SHORT_SHA}"
  docker pull ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA}
}

delete_temp_image_on_runner() {
  echo "Deleting ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME} (${CI_COMMIT_BRANCH}) at ${CI_COMMIT_SHORT_SHA}"
  docker rmi ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA}
}

# Tagging and pushing image generated through assembly
# ----------------------------------------

tag_images() {
  echo "Tagging ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME} (${CI_COMMIT_BRANCH}) at ${CI_COMMIT_SHORT_SHA}"

  docker tag ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA} \
    ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}_${CI_COMMIT_BRANCH}:${VERSION}
  docker tag ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA} \
    ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}_${CI_COMMIT_BRANCH}:latest
  docker tag ${CI_REGISTRY}/ci_temp/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA} \
    ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA}
}

push_images() {
  echo "Pushing ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}"

  docker push ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}_${CI_COMMIT_BRANCH}:${VERSION}
  docker push ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}_${CI_COMMIT_BRANCH}:latest
  docker push ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA}
}

delete_images() {
  echo "Cleaning ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME} for runner."

  docker rmi ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}_${CI_COMMIT_BRANCH}:${VERSION}
  docker rmi ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}_${CI_COMMIT_BRANCH}:latest
  docker rmi ${CI_REGISTRY}/${CI_PROJECT_NAMESPACE}/${CI_PROJECT_NAME}:${CI_COMMIT_SHORT_SHA}
}
$1
