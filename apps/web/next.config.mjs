/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "standalone",
  async rewrites() {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    return [
      {
        source: "/api/:path*",
        destination: `${apiUrl}/:path*`,
      },
      // Proxia artefatos (GLB) para o FastAPI — evita CORS e o frontend
      // não precisa saber a porta da API
      {
        source: "/artifacts/:path*",
        destination: `${apiUrl}/artifacts/:path*`,
      },
    ];
  },
};

export default nextConfig;
