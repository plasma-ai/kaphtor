"""Test E control models. None of the feature functions receives the hidden sign."""

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.special import logsumexp

ROLES = ("1s", "1p", "2s", "2p", "3s", "3p")


def features(x, level, role=None):
    if len(x) < 3:
        raise ValueError("At least three visible signs required")
    head, tail = x[0], x[-1]
    n = len(x) + 1
    # A local character predictor has length, two nearest signs and their interaction.
    f = [
        ("bias",),
        ("len", n),
        ("tail", tail),
        ("prev", x[-2]),
        ("adj", x[-2], tail),
        ("series", tail[:-1]),
        ("vowel", tail[-1]),
        ("end_len", tail, n),
    ]
    if level == "local":
        return f
    if level not in ("spelling", "role"):
        raise ValueError(level)
    f += [
        ("head", head),
        ("head_series", head[:-1]),
        ("head_vowel", head[-1]),
        ("head2", x[1]),
        ("first_pair", head, x[1]),
        ("both", head, tail),
        ("heads_len", head, n),
        ("series_pair", head[:-1], tail[:-1]),
        ("vowels", head[-1], tail[-1]),
    ]
    f += [("seen", s) for s in sorted(set(x))]
    if level == "role":
        if role not in ROLES:
            raise ValueError("missing or invalid role")
        p, number = role
        f += [
            ("person", p),
            ("number", number),
            ("role", role),
            ("role_head", role, head),
            ("number_head", number, head),
            ("role_len", role, n),
            ("role_tail", role, tail),
        ]
    return f


def matrix(rows, index, fitting=False):
    ids, ptr = [], [0]
    for fs in rows:
        for name in fs:
            if fitting:
                index.setdefault(name, len(index))
            if name in index:
                ids.append(index[name])
        ptr.append(len(ids))
    return csr_matrix((np.ones(len(ids)), ids, ptr), shape=(len(ptr) - 1, len(index)))


def norm(v):
    return v - logsumexp(v, axis=1, keepdims=True)


class Predictor:
    """Shared specification for all languages. Ridge penalty fixed before scoring."""

    def __init__(self, train, alphabet, level):
        self.level = level
        self.idx = {}
        self.outputs = {key: i for i, key in enumerate(alphabet)}
        k = len(alphabet)
        x = matrix((features(w.visible, level, w.meta.role) for w in train), self.idx, True)
        y = np.array([self.outputs[w.signs[-1]] for w in train])
        rows = np.arange(len(y))
        penalty = np.ones((len(self.idx), 1))
        penalty[self.idx[("bias",)]] = 0.1

        def objective(flat):
            weights = flat.reshape((-1, k))
            logp = norm(x @ weights)
            loss = -logp[rows, y].sum() + 0.5 * (penalty * weights**2).sum()
            grad = np.exp(logp)
            grad[rows, y] -= 1.0
            return loss, (x.T @ grad + penalty * weights).ravel()

        res = minimize(
            objective,
            np.zeros(len(self.idx) * k),
            method="L-BFGS-B",
            jac=True,
            options={"maxiter": 250, "ftol": 1e-9, "gtol": 1e-5},
        )
        if not res.success or not np.all(np.isfinite(res.x)):
            raise RuntimeError("Control fitting failed: " + str(res.message))
        self.weights = res.x.reshape((-1, k))
        self.status = {"features": len(self.idx), "iterations": int(res.nit), "converged": bool(res.success)}

    def forecast(self, visible, roles):
        if len(visible) != len(roles):
            raise ValueError("shape mismatch")
        x = matrix((features(v, self.level, r) for v, r in zip(visible, roles)), self.idx)
        lp = norm(x @ self.weights)
        if not np.isfinite(lp).all() or not np.allclose(np.exp(lp).sum(axis=1), 1.0, atol=1e-10, rtol=0):
            raise ArithmeticError("unnormalized prediction")
        return lp


def centered_adjustment(model, visible, roles):
    """Transfer only cue-specific logit contrasts. The uniform mean over six roles is subtracted."""
    # Terms shared across roles cancel. Compute the contrast once per edge configuration.
    if len(visible) != len(roles) or any(r not in ROLES for r in roles):
        raise ValueError("missing or invalid role")
    keys = [(v[0], v[-1], len(v), r) for v, r in zip(visible, roles)]
    unique = list(dict.fromkeys(keys))
    cache = {}
    for h, t, n, r in unique:
        key = (h, t, n)
        if key in cache:
            continue
        v = (h,) * (n - 1) + (t,)
        shared = set(features(v, "spelling"))
        diffs = matrix(([f for f in features(v, "role", u) if f not in shared] for u in ROLES), model.idx)
        contrib = diffs @ model.weights
        cache[key] = contrib - contrib.mean(axis=0)
    return np.array([cache[h, t, n][ROLES.index(r)] for h, t, n, r in keys])
