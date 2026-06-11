import GraphClient from "./GraphClient";

export async function generateStaticParams() {
  const ids = [
    "boutique_sharma", "boutique_mehta", "boutique_kapoor",
    "boutique_agarwal", "boutique_singhania", "boutique_malhotra",
    "boutique_patel", "boutique_gupta", "boutique_joshi", "boutique_bhatia",
    "ultra_hni_oberoi",
    "growth_story_nair", "growth_story_reddy", "growth_story_iyer",
    "growth_story_bhattacharya", "growth_story_menon", "growth_story_rao",
    "stressed_varma", "stressed_khanna", "stressed_pillai",
    "stressed_choudhary", "stressed_murthy", "stressed_wadia",
  ];
  return ids.map((family_id) => ({ family_id }));
}

export const dynamicParams = false;

export default async function GraphPage({ params }: { params: Promise<{ family_id: string }> }) {
  const { family_id } = await params;
  return <GraphClient familyId={family_id} />;
}
