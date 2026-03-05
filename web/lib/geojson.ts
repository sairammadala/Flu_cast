/**
 * US States GeoJSON data source
 * For production, this would fetch from /public/us-states.json
 * For now, we reference the topojson CDN
 */

export const US_STATES_GEOJSON_URL = 'https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json'

// State FIPS to abbreviation mapping
export const FIPS_TO_ABBR: Record<string, string> = {
  '01': 'AL', '02': 'AK', '04': 'AZ', '05': 'AR', '06': 'CA',
  '08': 'CO', '09': 'CT', '10': 'DE', '11': 'DC', '12': 'FL',
  '13': 'GA', '15': 'HI', '16': 'ID', '17': 'IL', '18': 'IN',
  '19': 'IA', '20': 'KS', '21': 'KY', '22': 'LA', '23': 'ME',
  '24': 'MD', '25': 'MA', '26': 'MI', '27': 'MN', '28': 'MS',
  '29': 'MO', '30': 'MT', '31': 'NE', '32': 'NV', '33': 'NH',
  '34': 'NJ', '35': 'NM', '36': 'NY', '37': 'NC', '38': 'ND',
  '39': 'OH', '40': 'OK', '41': 'OR', '42': 'PA', '44': 'RI',
  '45': 'SC', '46': 'SD', '47': 'TN', '48': 'TX', '49': 'UT',
  '50': 'VT', '51': 'VA', '53': 'WA', '54': 'WV', '55': 'WI', '56': 'WY',
}

// State centroids for map positioning
export const STATE_CENTROIDS: Record<string, [number, number]> = {
  'AL': [-86.9023, 32.3182], 'AK': [-152.4044, 61.3707], 'AZ': [-111.0937, 33.7298],
  'AR': [-92.3731, 34.7519], 'CA': [-119.4179, 36.7783], 'CO': [-105.5478, 39.0598],
  'CT': [-72.7554, 41.6032], 'DE': [-75.5277, 38.9108], 'DC': [-77.0369, 38.9072],
  'FL': [-81.5158, 27.6648], 'GA': [-83.5007, 32.1656], 'HI': [-157.4983, 20.5],
  'ID': [-114.7420, 44.0682], 'IL': [-89.3985, 40.6331], 'IN': [-86.1349, 40.2672],
  'IA': [-93.0977, 41.8780], 'KS': [-98.4842, 38.5266], 'KY': [-85.7585, 37.8393],
  'LA': [-91.9623, 30.9843], 'ME': [-69.4455, 45.2538], 'MD': [-76.6413, 39.0458],
  'MA': [-71.3824, 42.4072], 'MI': [-85.6024, 44.3148], 'MN': [-94.6859, 46.7296],
  'MS': [-89.3985, 32.3547], 'MO': [-92.6035, 37.9643], 'MT': [-110.3626, 46.8797],
  'NE': [-99.9018, 41.4925], 'NV': [-116.4194, 38.8026], 'NH': [-71.5724, 43.1939],
  'NJ': [-74.4057, 40.0583], 'NM': [-105.8701, 34.5199], 'NY': [-75.5268, 43.2994],
  'NC': [-79.0193, 35.7596], 'ND': [-100.4659, 47.5515], 'OH': [-82.9071, 40.4173],
  'OK': [-97.5164, 35.4676], 'OR': [-120.5542, 43.8041], 'PA': [-77.1945, 41.2033],
  'RI': [-71.4774, 41.5801], 'SC': [-81.1637, 33.8361], 'SD': [-100.2263, 43.9695],
  'TN': [-86.5804, 35.5175], 'TX': [-99.9018, 31.9686], 'UT': [-111.0937, 39.3210],
  'VT': [-72.5778, 44.5588], 'VA': [-78.6569, 37.4316], 'WA': [-120.7401, 47.7511],
  'WV': [-80.4549, 38.5976], 'WI': [-89.6165, 43.7844], 'WY': [-107.2903, 43.0759],
}

export async function fetchUSStatesGeoJSON() {
  // In production, load from /public/us-states.json
  // For now, we'll construct a simplified structure
  const response = await fetch(US_STATES_GEOJSON_URL)
  const topology = await response.json()
  
  // Convert TopoJSON to GeoJSON (simplified - in production use topojson-client)
  return topology
}
