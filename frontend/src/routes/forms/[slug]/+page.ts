import type { PageLoad } from './$types';
import { PUBLIC_API_BASE_URL } from '$env/static/public';
import { error } from '@sveltejs/kit';

interface Deal {
  buyer_discord_id: string;
  seller_discord_id: string;
  commission: number;
  created_at: string;
  deal_id: string;
  price: number;
  product: string;
  status: string;
}

export const load: PageLoad = async ({ params }) => {
  const deal_id = params.slug;

  const response = await fetch(`${PUBLIC_API_BASE_URL}/deals/${deal_id}`);

  if (response.ok) {
    const deal: Deal = await response.json();
    return { deal };
  } else if (response.status === 404) {
    console.error('Deal not found');
    error(404, 'Deal not found');
  } else {
    console.error('Failed to fetch deal data');
    error(500, 'Failed to fetch deal data');
  }
};
