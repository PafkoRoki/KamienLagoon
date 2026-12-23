import io,contextlib
from zones import Z,site
from shapely import affinity
from shapely.ops import unary_union
dev=affinity.translate(unary_union([Z[z] for z in('1MW','2MW','3MW','4UMW','5MN','6MR','7KS')]).intersection(site),-222950,-687925)
