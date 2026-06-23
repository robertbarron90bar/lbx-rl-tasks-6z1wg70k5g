ARG BASE_IMAGE=lbx-tasks-base
ARG BASE_TAG=runtime-ml-core-py313-local
ARG PROBLEM_DIR=problems/
FROM ${BASE_IMAGE}:${BASE_TAG}
USER root

# No extra system packages needed — pure Python solver
COPY ${PROBLEM_DIR}data/ /data/
COPY ${PROBLEM_DIR}scorer/ /scorer/
COPY ${PROBLEM_DIR}solution/ /solution/

USER user
