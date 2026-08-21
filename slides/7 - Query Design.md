---
theme: hftm
footer: 'Database Development | Query Design'
class: query-design
---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Query Design</h1>
  <p class="date-author">Block 5 | Database Development | Autor: Simon Erhardt</p>
</div>

---
# Ziel dieses Blocks

- Query-Form zur Anforderung passend wählen
- einfache Repository Methods einordnen
- JPQL über Entities lesen und einsetzen
- DTO-Projektionen bewusst gestalten
- native SQL für Reporting begründen
- Soft Deletes und Aggregationen im Review prüfen

---
# Eine Anforderung, drei Wege

<div class="scenario">
  <p>«Zeige aktive Tickets eines Status, neueste zuerst.»</p>
</div>

1. Repository Method
2. JPQL
3. native SQL

<div class="query-question">
  <p class="question-label">Leitfrage</p>
  <p>Welche Form macht diese Anforderung für das Team am klarsten?</p>
</div>

<!--
Einstieg: Die Klasse sammelt Vor- und Nachteile, ohne schon eine richtige Antwort festzulegen.
-->

---
# Die Query beginnt bei der API

![w:1100](img/query-design-flow.svg?v=2)

---
# Gute Query Design fragt

| Kriterium | Frage |
| --- | --- |
| Lesbarkeit | Ist die Absicht in einem Satz klar? |
| Wartbarkeit | Ist der Vertrag am richtigen Ort gekapselt? |
| Schema-Nähe | Sprechen wir über Entities oder Tabellen? |
| Datenmenge | Braucht die API alle Felder? |
| Wachstum | Welche Annahme prüfen wir später? |

---
# Repository Method

<pre class="syntax-code"><code><span class="code-type">List</span>&lt;<span class="code-type">TicketEntity</span>&gt;
    <span class="code-method">findByStatusAndDeletedAtIsNullOrderByCreatedAtDesc</span>(
        <span class="code-type">String</span> status
    );</code></pre>

- Statusfilter
- aktive Tickets
- absteigend nach Erstellzeitpunkt

Gut, weil die ganze Absicht noch lesbar ist.

---
# API dazu

<pre class="syntax-code"><code><span class="code-keyword">GET</span> /api/tickets<span class="code-string">?status=open</span></code></pre>

<pre class="syntax-code"><code><span class="code-annotation">@GetMapping</span>
<span class="code-type">List</span>&lt;<span class="code-type">TicketResponse</span>&gt; <span class="code-method">findTickets</span>(
    <span class="code-annotation">@RequestParam</span>(required = false) <span class="code-type">String</span> status
) { ... }</code></pre>

Repository Method = gute Wahl für einfache, feste Filter.

---
# Wann wird der Name zu lang?

<pre class="syntax-code"><code><span class="code-method">findByStatusAndPriorityAndCreatedAtAfterAndDeletedAtIsNull</span>
    <span class="code-method">OrderByPriorityDescCreatedAtDesc</span>(...)</code></pre>

Nicht zwingend falsch.

Aber:

- schwierig zu überblicken
- optionales Verhalten bleibt verborgen
- Projektion und Aggregation passen nicht gut hinein

---
# JPQL spricht über Entities

<div class="query-comparison">

| JPQL | native SQL |
| --- | --- |
| `TicketEntity` | `app_starter.tickets` |
| `t.createdAt` | `t.created_at` |
| `t.deletedAt` | `t.deleted_at` |

</div>

<div class="query-principle">
  <p>JPQL passt zu einer fachlichen Abfrage über das Objektmodell.</p>
</div>

---
# Liste braucht nicht die ganze Entity

```java
@Value
public class TicketListItemResponse {
    Long id;
    String title;
    String status;
    String priority;
    OffsetDateTime createdAt;
}
```

Frage:

> Welche Felder fehlen bewusst?

<!--
Antworten sammeln: externalReference, version, updatedAt, deletedAt und alle technischen Entity-Details.
-->

---
# JPQL Constructor-Projektion

<pre class="syntax-code"><code><span class="code-keyword">SELECT new</span> ...<span class="code-type">TicketListItemResponse</span>(
    t.id, t.title, t.status, t.priority, t.createdAt
)
<span class="code-keyword">FROM</span> <span class="code-type">TicketEntity</span> t
<span class="code-keyword">WHERE</span> t.deletedAt <span class="code-keyword">IS NULL</span>
  <span class="code-keyword">AND</span> (:status <span class="code-keyword">IS NULL OR</span> t.status = :status)
<span class="code-keyword">ORDER BY</span> t.createdAt <span class="code-keyword">DESC</span></code></pre>

---
# API für die Übersicht

<pre class="syntax-code"><code><span class="code-keyword">GET</span> /api/tickets/overview<span class="code-string">?status=open</span></code></pre>

Die API verspricht nur:

- ID
- Titel
- Status
- Priorität
- Erstellzeitpunkt

<div class="takeaway">
  <p>Eine Projektion ist zuerst ein klarer Vertrag.</p>
</div>

---
# Report-Anforderung

<div class="scenario">
  <p>«Wie viele aktive Tickets gibt es pro Status und Priorität,<br>und wie viele Kommentare gehören dazu?»</p>
</div>

<div class="report-needs">
  <p>Braucht:</p>
  <ul>
    <li>zwei Tabellen</li>
    <li>Gruppierung</li>
    <li>zwei unterschiedliche Zählungen</li>
  </ul>
</div>

<p class="report-conclusion">Native SQL macht diese Struktur sichtbar.</p>

---
# Native SQL für den Report

<pre class="syntax-code"><code><span class="code-keyword">SELECT</span> t.status, t.priority,
       <span class="code-method">COUNT</span>(<span class="code-keyword">DISTINCT</span> t.id) <span class="code-keyword">AS</span> <span class="code-string">"ticketCount"</span>,
       <span class="code-method">COUNT</span>(c.id) <span class="code-keyword">AS</span> <span class="code-string">"commentCount"</span>
<span class="code-keyword">FROM</span> <span class="code-type">app_starter.tickets</span> t
<span class="code-keyword">LEFT JOIN</span> <span class="code-type">app_starter.ticket_comments</span> c <span class="code-keyword">ON</span> c.ticket_id = t.id
<span class="code-keyword">WHERE</span> t.deleted_at <span class="code-keyword">IS NULL</span>
<span class="code-keyword">GROUP BY</span> t.status, t.priority;</code></pre>

---
# Warum `LEFT JOIN`?

<div class="join-comparison">

| Join | Folge |
| --- | --- |
| `JOIN` | Tickets ohne Kommentar verschwinden |
| `LEFT JOIN` | jedes aktive Ticket bleibt sichtbar |

</div>

<div class="aggregation-question">
  <p>Warum <code>COUNT(DISTINCT t.id)</code>?</p>

> Zwei Kommentare dürfen nicht aus einem Ticket zwei Tickets machen.

</div>

---
# Zwei Projektionen, zwei Rollen

```text
native SQL
    -> TicketStatusPriorityReportProjection
    -> TicketStatusPriorityReportResponse
    -> API
```

- interne Projektion: technische SQL-Aliase
- Response-DTO: bewusster API-Vertrag

---
# Soft Delete ist Teil jeder Query

| Form | Filter |
| --- | --- |
| Repository Method | `AndDeletedAtIsNull` |
| JPQL | `t.deletedAt IS NULL` |
| native SQL | `t.deleted_at IS NULL` |

<div class="takeaway">
  <p>«Aktiv» ist eine fachliche Bedingung, kein optionales Detail.</p>
</div>

---
# Query Review in Paaren

- Welche Anforderung beantwortet die Query?
- Ist die Form die kleinste verständliche Wahl?
- Werden nur benötigte Felder geladen?
- Fehlen Sichtbarkeitsfilter?
- Zählt eine Aggregation durch Joins mehrfach?

---
# Entscheidungsmatrix

| Anforderung | Passende erste Wahl |
| --- | --- |
| Tickets eines Status | Repository Method |
| schlanke Ticketliste mit optionalem Filter | JPQL + DTO |
| Anzahl Tickets und Kommentare pro Gruppe | native SQL |
| PostgreSQL-spezifische Auswertung | native SQL |

<div class="decision-note">
  <p>Keine Technik gewinnt immer.</p>
</div>

---
# Merksatz

<div class="takeaway">
  <p>Wähle die kleinste Query-Form, die die fachliche Anforderung klar, vollständig und testbar ausdrückt.</p>
</div>
