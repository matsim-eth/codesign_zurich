# One operating system and one set of libraries for every calculation of zrt, so that every computer gives the same
# digits. Built with `zrt container build`, for linux/amd64 only.

# Empty on purpose. `zrt container build --wheels FOLDER` puts FOLDER in its place
# (`docker build --build-context wheels=FOLDER`), so that pip takes the packages from there.
FROM scratch AS wheels

FROM python:3.12-slim-bookworm@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7

# Each package is fixed by version and checksum. The build of PyTorch without a graphics card is only in its own index.
RUN --mount=type=bind,source=requirements.lock,target=/requirements.lock \
    --mount=type=bind,from=wheels,target=/wheels \
    if ls /wheels/*.whl >/dev/null 2>&1; then \
        from="--no-index --find-links /wheels"; \
    else \
        from="--extra-index-url https://download.pytorch.org/whl/cpu"; \
    fi \
    && pip install --no-cache-dir --no-deps --require-hashes --root-user-action=ignore $from -r /requirements.lock \
    && pip check

ARG ID=unknown
# The C library chooses its code by the processor (for example of the exponential): switch the newer variants off.
ENV GLIBC_TUNABLES=glibc.cpu.hwcaps=-AVX,-AVX2,-FMA,-FMA4 \
    PYTHONDONTWRITEBYTECODE=1 \
    ZRT_IMAGE=$ID
