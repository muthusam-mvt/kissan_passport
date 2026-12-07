/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    const rawBackend = (process.env.BACKEND_API_URL || 'http://localhost:8000/api/:path*').replace(/\/+$/, '');
    const destination = rawBackend.includes('/api/') ? rawBackend : `${rawBackend}/api/:path*`;
    return [
      {
        source: '/api/:path*',
        destination,
      },
    ]
  },
}

module.exports = nextConfig
