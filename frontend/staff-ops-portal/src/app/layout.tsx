import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Staff Ops Portal",
  description: "Internal Bank Staff Operations Portal",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
