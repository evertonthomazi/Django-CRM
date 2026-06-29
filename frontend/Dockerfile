FROM node:22-slim

# Enable pnpm via corepack
RUN corepack enable && corepack prepare pnpm@10.18.2 --activate

# Non-interactive: skip the modules-purge TTY prompt that breaks `pnpm dev` in containers
ENV CI=true

WORKDIR /app

# Install dependencies (layer cached)
COPY package.json pnpm-lock.yaml* ./
RUN pnpm install --no-frozen-lockfile

EXPOSE 5173

CMD ["pnpm", "dev", "--host", "0.0.0.0"]
