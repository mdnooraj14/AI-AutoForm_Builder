# Frontend Dockerfile
FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm ci

# Copy app
COPY . .

# Build Next.js
RUN npm run build

# Run Next.js
EXPOSE 3000
CMD ["npm", "start"]
