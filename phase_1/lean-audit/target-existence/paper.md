# The front of policies with a tolerance: definitions, proposition and proof

Source of the audit (22 Dec 2026). Items D1 and A1 are copied verbatim from `phase_1/scoping.tex`, section *Target*
(lines 49-66). Items D2 and P1, with the proof of P1, are the proposal of 22 Dec 2026 for that section.
Notation: $\mathbb{R}^n$ carries the usual topology. $X_O$ carries a topology; nothing more is stated about it.

## D1. Target (scoping.tex, section Target, lines 49-66)

Let $X_M$ be the set of policies of the municipality, $X_O$ the set of strategies of the robotaxi operator and,
for $x_M \in X_M$, $X_O(x_M) \subseteq X_O$ the strategies that $x_M$ allows. Let
$\mathcal{D} = \{(x_M, x_O) : x_M \in X_M,\ x_O \in X_O(x_M)\}$. Let $\Pi : \mathcal{D} \to \mathbb{R}$ be the
operator's profit, $F : \mathcal{D} \to \mathbb{R}^k$ the municipality's objectives, each to be minimised,
and $G : \mathcal{D} \to \mathbb{R}^h$ its constraints. Let $\varepsilon \ge 0$.
Let $\le$ be the componentwise order on $\mathbb{R}^n$, for every $n$. For $a, b \in \mathbb{R}^k$, let
$a \prec b$ if $a \le b$ and $a \ne b$. For $\mathcal{A}, \mathcal{B} \subseteq \mathbb{R}^k$, let
$\mathcal{A} \sqsubseteq \mathcal{B}$ if $\forall a \in \mathcal{A}\ \exists b \in \mathcal{B} : a \le b$, and
$\mathcal{A} \sqsubset \mathcal{B}$ if $\mathcal{A} \sqsubseteq \mathcal{B}$ and $\mathcal{B} \not\sqsubseteq \mathcal{A}$. Then:

$$
\begin{aligned}
\mathrm{BR}_\varepsilon(x_M) &= \{x_O \in X_O(x_M) : \Pi(x_M, x_O) \ge \max_{x'_O \in X_O(x_M)} \Pi(x_M, x'_O) - \varepsilon\}, \\
W_\varepsilon(x_M) &= \{x_O \in \mathrm{BR}_\varepsilon(x_M) : \nexists\, x'_O \in \mathrm{BR}_\varepsilon(x_M),\ F(x_M, x_O) \prec F(x_M, x'_O)\}, \\
O_\varepsilon(x_M) &= F(x_M, W_\varepsilon(x_M)), \\
Q_\varepsilon &= \{x_M \in X_M : G(x_M, x_O) \le 0\ \forall x_O \in \mathrm{BR}_\varepsilon(x_M)\}, \\
P_\varepsilon &= \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\ O_\varepsilon(x'_M) \sqsubset O_\varepsilon(x_M)\}.
\end{aligned}
$$

## A1. Standing assumption (scoping.tex, section Target, lines 53-54)

For every $x_M \in X_M$, $X_O(x_M)$ is non-empty and compact, and $\Pi(x_M, \cdot)$ and $F(x_M, \cdot)$ are
continuous.

## D2. Tolerance (proposal of 22 Dec 2026)

Let $\delta \in \mathbb{R}^k$ with $\delta_i > 0$ for every $i$, and let $e_i$ be the $i$-th unit vector of
$\mathbb{R}^k$. For $\mathcal{A} \subseteq \mathbb{R}^k$ and $v \in \mathbb{R}^k$, let
$\mathcal{A} + v = \{a + v : a \in \mathcal{A}\}$. For $\mathcal{A}, \mathcal{B} \subseteq \mathbb{R}^k$, let

$$
\mathcal{A} \sqsubset_\delta \mathcal{B} \iff \exists\, i \in \{1, \dots, k\} : \mathcal{A} + \delta_i e_i \sqsubseteq \mathcal{B},
$$

$$
P_{\varepsilon,\delta} = \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\ O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)\}.
$$

## P1. Proposition (proposal of 22 Dec 2026)

Let $\delta \in \mathbb{R}^k$ with $\delta_i > 0$ for every $i$. Assume $Q_\varepsilon \ne \emptyset$ and
$\inf_{\mathcal{D}} F_j > -\infty$ for every $j \in \{1, \dots, k\}$. Then:

- (a) $P_{\varepsilon,\delta} \ne \emptyset$;
- (b) $\forall x_M \in Q_\varepsilon \setminus P_{\varepsilon,\delta}\ \exists\, x^*_M \in P_{\varepsilon,\delta} : O_\varepsilon(x^*_M) \sqsubset_\delta O_\varepsilon(x_M)$;
- (c) $P_\varepsilon \subseteq P_{\varepsilon,\delta}$.

## Proof of P1

1. Let $x_M \in X_M$ and $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)} F_j(x_M, x_O)$ for every $j$. The
   maximum is attained: $\mathrm{BR}_\varepsilon(x_M)$ is closed in the compact $X_O(x_M)$, and $F(x_M, \cdot)$ is
   continuous (A1).
2. Every point of the compact set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$ lies below a maximal point of that set, so
   $$\sup_{a \in O_\varepsilon(x_M)} a_j = s_j(x_M) \quad \forall j.$$
3. Let $O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$, with index $i$. Then every $a' \in O_\varepsilon(x'_M)$
   has some $b \in O_\varepsilon(x_M)$ with $a' + \delta_i e_i \le b \le s(x_M)$. So
   $$s(x'_M) + \delta_i e_i \le s(x_M). \qquad (1)$$
4. Let $\varphi = \sum_j s_j / \delta_j$. By (1),
   $$\varphi(x'_M) \le \varphi(x_M) - 1, \qquad \varphi \ge \sum_j \inf_{\mathcal{D}} F_j / \delta_j =: \varphi_{\min}.$$
5. Take $x^0 \in Q_\varepsilon$. While $x^n \notin P_{\varepsilon,\delta}$, take $x^{n+1} \in Q_\varepsilon$ with
   $O_\varepsilon(x^{n+1}) \sqsubset_\delta O_\varepsilon(x^n)$. Then $\varphi(x^n) \le \varphi(x^0) - n$, so the chain
   stops at some $N \le \varphi(x^0) - \varphi_{\min}$, with $x^N \in P_{\varepsilon,\delta}$. This proves (a).
6. $\sqsubset_\delta$ is transitive: $\mathcal{A} + \delta_i e_i \sqsubseteq \mathcal{B}$ and
   $\mathcal{B} + \delta_j e_j \sqsubseteq \mathcal{C}$ give $\mathcal{A} + \delta_i e_i \sqsubseteq \mathcal{C}$. So
   $O_\varepsilon(x^N) \sqsubset_\delta O_\varepsilon(x^0)$ when $N \ge 1$. This proves (b).
7. By (1), $s_i(x'_M) < s_i(x_M)$, so $O_\varepsilon(x_M) \not\sqsubseteq O_\varepsilon(x'_M)$. Hence
   $O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$ implies $O_\varepsilon(x'_M) \sqsubset O_\varepsilon(x_M)$.
   Therefore $P_\varepsilon \subseteq P_{\varepsilon,\delta}$. This proves (c). $\blacksquare$
