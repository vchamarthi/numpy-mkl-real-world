"""The control: a job where Intel's NumPy is not expected to help.

Sorts the same bike trips into 12 groups with scikit-learn's KMeans. Its time goes to matrix
multiplication, where the two math libraries are about equal.
"""
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from common import report, step
from trips import load_trips, trip_table

with step("read files"):
    trips = load_trips()

with step("analysis"):
    X = StandardScaler().fit_transform(trip_table(trips))
    start = X[:: len(X) // 12][:12]                             # fixed start, so no random numbers
    groups = KMeans(12, init=start, n_init=1, max_iter=100).fit(X)

report({"spread within groups": float(groups.inertia_), "rounds": int(groups.n_iter_)})
