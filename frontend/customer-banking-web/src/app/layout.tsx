import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Customer Banking",
  description: "External Customer Banking Web Portal",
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
