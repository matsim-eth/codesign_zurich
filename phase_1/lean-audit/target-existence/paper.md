# The front of policies with a tolerance: definitions, propositions and proofs

Source of the audit (30 Dec 2026). Items D1, A1 and D2 are the definitions and the assumption of `phase_1/scoping.tex`,
section *Target*. P1, P2, R1 and R2 are the statements of that section on the relation between policies and on the
front, with their proofs.
Notation: $\mathbb{R}^n$ carries the usual topology. $X_O$ carries a topology; nothing more is stated about it.

## D1. Target

Let $X_M$ be the set of policies of the municipality, $X_O$, a topological space, the set of strategies of the
robotaxi operator and, for $x_M \in X_M$, $X_O(x_M) \subseteq X_O$ the strategies that $x_M$ allows. Let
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

## A1. Standing assumption

For every $x_M \in X_M$, $X_O(x_M)$ is non-empty and compact, and $\Pi(x_M, \cdot)$ and $F(x_M, \cdot)$ are
continuous.

## D2. Tolerance

Let $\delta \in \mathbb{R}^k$ with $\delta_i > 0$ for every $i$. For $\mathcal{A}, \mathcal{B} \subseteq \mathbb{R}^k$, let
$\mathcal{A} \sqsubset_\delta \mathcal{B}$ if $\mathcal{A} \sqsubseteq \mathcal{B}$ and

$$
\exists\, i\ \exists b \in \mathcal{B}\ \forall a \in \mathcal{A} : a_i + \delta_i \le b_i.
$$

Then

$$
P_{\varepsilon,\delta} = \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\ O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)\}.
$$

## P1. Proposition: the relation

Let $\mathcal{A}, \mathcal{B}, \mathcal{C} \subseteq \mathbb{R}^k$. Then:

- (a) $\mathcal{A} \not\sqsubset_\delta \mathcal{A}$;
- (b) $\mathcal{A} \sqsubset_\delta \mathcal{B}$ and $\mathcal{B} \sqsubset_\delta \mathcal{C}$ imply
  $\mathcal{A} \sqsubset_\delta \mathcal{C}$.

So $\sqsubset_\delta$ is a strict partial order on the subsets of $\mathbb{R}^k$.

- (c) For $k \ge 1$, the relation "$\mathcal{A} \not\sqsubset_\delta \mathcal{B}$ and
  $\mathcal{B} \not\sqsubset_\delta \mathcal{A}$" is not transitive.

## Proof of P1

1. Let $\mathcal{A} \sqsubset_\delta \mathcal{A}$, with $i$ and $b \in \mathcal{A}$. With $a = b$, $b_i + \delta_i \le b_i$,
   against $\delta_i > 0$. This proves (a).
2. Let $\mathcal{A} \sqsubset_\delta \mathcal{B} \sqsubset_\delta \mathcal{C}$, the first with $i$ and $b \in \mathcal{B}$. By
   $\mathcal{B} \sqsubseteq \mathcal{C}$, $\exists c \in \mathcal{C} : b \le c$. Then
   $$a_i + \delta_i \le b_i \le c_i \quad \forall a \in \mathcal{A},$$
   and $\mathcal{A} \sqsubseteq \mathcal{B} \sqsubseteq \mathcal{C}$ gives $\mathcal{A} \sqsubseteq \mathcal{C}$. This proves (b).
3. Let $\mathcal{A} = \{0\}$, $\mathcal{B} = \{0.6\,\delta\}$ and $\mathcal{C} = \{1.2\,\delta\}$. Then
   $\mathcal{A} \sqsubset_\delta \mathcal{C}$, but neither of $\mathcal{A}, \mathcal{B}$ beats the other, and neither of
   $\mathcal{B}, \mathcal{C}$ does. This proves (c). $\blacksquare$

## P2. Proposition: the front

- (a) $P_\varepsilon \subseteq P_{\varepsilon,\delta}$.

Assume $Q_\varepsilon \ne \emptyset$ and $\inf_{\mathcal{D}} F_j > -\infty$ for every $j \in \{1, \dots, k\}$. Then:

- (b) $P_{\varepsilon,\delta} \ne \emptyset$;
- (c) $\forall x_M \in Q_\varepsilon \setminus P_{\varepsilon,\delta}\ \exists\, x^*_M \in P_{\varepsilon,\delta} : O_\varepsilon(x^*_M) \sqsubset_\delta O_\varepsilon(x_M)$.

## Proof of P2

1. Let $\mathcal{A} \sqsubset_\delta \mathcal{B}$, with $i$ and $b \in \mathcal{B}$. If $\mathcal{B} \sqsubseteq \mathcal{A}$,
   then $b \le a'$ for some $a' \in \mathcal{A}$, and $a'_i + \delta_i \le b_i \le a'_i$, against $\delta_i > 0$. So
   $\mathcal{A} \sqsubset_\delta \mathcal{B}$ implies $\mathcal{A} \sqsubset \mathcal{B}$. Therefore
   $P_\varepsilon \subseteq P_{\varepsilon,\delta}$. This proves (a).
2. Let $x_M \in X_M$ and $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)} F_j(x_M, x_O)$ for every $j$. The
   maximum is attained: $\mathrm{BR}_\varepsilon(x_M)$ is closed in the compact $X_O(x_M)$, because
   $\Pi(x_M, \cdot)$ is continuous, and $F(x_M, \cdot)$ is continuous (A1).
3. Every point of the compact set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$ lies below a maximal point of that set, so
   $$\max_{a \in O_\varepsilon(x_M)} a_j = s_j(x_M) \quad \forall j.$$
4. Let $O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$, with index $i$. By step 3,
   $O_\varepsilon(x'_M) \sqsubseteq O_\varepsilon(x_M)$ gives $s(x'_M) \le s(x_M)$, and
   $$s_i(x'_M) + \delta_i \le s_i(x_M). \qquad (1)$$
5. Let $\varphi = \sum_j s_j / \delta_j$. By step 4,
   $$\varphi(x'_M) \le \varphi(x_M) - 1, \qquad \varphi \ge \sum_j \inf_{\mathcal{D}} F_j / \delta_j =: \varphi_{\min}.$$
6. Take $x^0 \in Q_\varepsilon$. While $x^n \notin P_{\varepsilon,\delta}$, take $x^{n+1} \in Q_\varepsilon$ with
   $O_\varepsilon(x^{n+1}) \sqsubset_\delta O_\varepsilon(x^n)$. Then $\varphi(x^n) \le \varphi(x^0) - n$, so the chain
   stops at some $N \le \varphi(x^0) - \varphi_{\min}$, with $x^N \in P_{\varepsilon,\delta}$. This proves (b).
7. By P1 (b), $O_\varepsilon(x^N) \sqsubset_\delta O_\varepsilon(x^0)$ when $N \ge 1$. This proves (c). $\blacksquare$

## R1. Remark: the relation between two policies

For $x_M, x'_M \in X_M$,

$$
O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M) \iff O_\varepsilon(x'_M) \sqsubseteq O_\varepsilon(x_M)\ \text{and}\
\exists\, i : \max_{a \in O_\varepsilon(x'_M)} a_i + \delta_i \le \max_{b \in O_\varepsilon(x_M)} b_i.
$$

It follows from step 3 of the proof of P2.

## R2. Remark: the front without tolerance can be empty

$P_\varepsilon$ can be empty under A1, also with $Q_\varepsilon \ne \emptyset$ and every $F_j$ bounded below on $\mathcal{D}$. Let
$k = h = 1$, $X_M = \mathbb{N}$, $X_O = \{0\}$, $X_O(n) = X_O$, $\Pi = 0$, $F(n, 0) = 1/(n+1)$ and $G = 0$. Then
$O_\varepsilon(n) = \{1/(n+1)\}$, and $O_\varepsilon(n+1) \sqsubset O_\varepsilon(n)$ for every $n$.
