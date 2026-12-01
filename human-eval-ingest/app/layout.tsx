export const metadata = {
  title: "ECHO human-eval ingest",
  description: "Durable submit endpoint for ECHO-AI human evaluation scores",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "Georgia, serif", margin: "2rem", lineHeight: 1.5 }}>
        {children}
      </body>
    </html>
  );
}
