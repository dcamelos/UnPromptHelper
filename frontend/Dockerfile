FROM oven/bun:1-alpine

WORKDIR /app

# Copiamos los archivos de configuración de dependencias
COPY package.json bun.lockb* bun.lock* ./

# Instalamos de forma limpia y ultra rápida
RUN bun install --frozen-lockfile

COPY . .

EXPOSE 3000

CMD ["bun", "run", "dev"]
