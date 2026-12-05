# RollSense Web — Nuxt 3 SSR (Nitro node-server preset).
# Build context is apps/web/. The API origin is baked into the Nitro proxy
# rules at build time and overridable at runtime via NUXT_PUBLIC_API_ORIGIN.

FROM node:22-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
# The proxy target must resolve inside the compose network.
ARG API_ORIGIN=http://api:8000
ENV NUXT_PUBLIC_API_ORIGIN=$API_ORIGIN \
    API_ORIGIN=$API_ORIGIN
RUN npm run build

FROM node:22-alpine

ENV NODE_ENV=production \
    PORT=3000 \
    HOST=0.0.0.0 \
    NUXT_PUBLIC_API_ORIGIN=http://api:8000

WORKDIR /app
COPY --from=build /app/.output .output

RUN addgroup -S appgroup && adduser -S appuser -G appgroup
USER appuser

EXPOSE 3000

# /health is proxied to the API, so this also proves the upstream is reachable.
HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=3 \
    CMD ["wget", "-qO-", "http://127.0.0.1:3000/health"]

CMD ["node", ".output/server/index.mjs"]
