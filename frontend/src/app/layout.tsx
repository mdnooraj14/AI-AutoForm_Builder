import "./globals.css";

export const metadata = {
  title: "AutoForm Builder",
  description: "AI Powered Dynamic Form Builder",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}