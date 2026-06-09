import FamilyDetailClient from "./FamilyDetailClient";

// All known family slugs across every scenario — required for static export.
export async function generateStaticParams() {
  const slugs = [
    // boutique
    "mehta", "kapoor", "sharma", "agarwal", "singhania",
    "malhotra", "patel", "gupta", "joshi", "bhatia",
    // ultra_hni
    "oberoi",
    // growth_story
    "nair", "reddy", "iyer", "bhattacharya", "menon", "rao",
    // stressed
    "varma", "khanna", "pillai", "choudhary", "murthy", "wadia",
  ];
  return slugs.map((id) => ({ id }));
}

export const dynamicParams = false;

export default async function FamilyDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <FamilyDetailClient id={id} />;
}
