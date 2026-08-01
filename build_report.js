const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow,
  TableCell, WidthType, ShadingType, AlignmentType, BorderStyle,
  ImageRun, Header, Footer, PageNumber, LevelFormat, convertInchesToTwip
} = require("docx");

const BLUE = "1D4ED8";
const GREEN = "16A34A";
const GRAY = "6B7280";

function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 300, after: 150 },
    children: [new TextRun({ text, bold: true, color: BLUE, size: 30 })],
  });
}
function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 250, after: 120 },
    children: [new TextRun({ text, bold: true, color: "111827", size: 24 })],
  });
}
function body(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 140, line: 300 },
    children: [new TextRun({ text, size: 22, ...opts })],
  });
}
function bullet(text) {
  return new Paragraph({
    numbering: { reference: "bullet-list", level: 0 },
    spacing: { after: 80 },
    children: [new TextRun({ text, size: 22 })],
  });
}
function image(path, width, height) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 100, after: 200 },
    children: [
      new ImageRun({ type: "png", data: fs.readFileSync(path), transformation: { width, height } }),
    ],
  });
}
function caption(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 260 },
    children: [new TextRun({ text, italics: true, size: 19, color: GRAY })],
  });
}

function cell(text, opts = {}) {
  return new TableCell({
    width: { size: opts.width || 1500, type: WidthType.DXA },
    shading: opts.header ? { type: ShadingType.CLEAR, fill: BLUE } : undefined,
    margins: { top: 80, bottom: 80, left: 100, right: 100 },
    children: [
      new Paragraph({
        children: [
          new TextRun({
            text,
            bold: !!opts.header,
            color: opts.header ? "FFFFFF" : "111827",
            size: 20,
          }),
        ],
      }),
    ],
  });
}

const profileRows = [
  ["Segment", "Customers", "% Base", "Avg Income", "Spending Score", "Freq/yr", "Avg Order", "Recency (days)"],
  ["Premium Loyalists", "254", "25.4%", "$94,466", "85.4", "18.2", "$138.3", "9.8"],
  ["Budget Shoppers", "299", "29.9%", "$35,119", "35.5", "13.9", "$26.1", "18.9"],
  ["Occasional Big Spenders", "196", "19.6%", "$78,343", "64.8", "3.8", "$216.7", "44.2"],
  ["At-Risk / Dormant", "251", "25.1%", "$50,792", "19.4", "2.0", "$40.6", "145.8"],
];

const widths = [2600, 1300, 1000, 1400, 1500, 1000, 1300, 1500];
const profileTable = new Table({
  width: { size: 11600, type: WidthType.DXA },
  columnWidths: widths,
  rows: profileRows.map((r, i) =>
    new TableRow({
      children: r.map((t, j) => cell(t, { header: i === 0, width: widths[j] })),
    })
  ),
});

const doc = new Document({
  numbering: {
    config: [{
      reference: "bullet-list",
      levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: convertInchesToTwip(0.3), hanging: convertInchesToTwip(0.2) } } } }],
    }],
  },
  sections: [{
    properties: {
      page: { size: { width: 12240, height: 15840 }, margin: { top: 1000, bottom: 1000, left: 1100, right: 1100 } },
    },
    headers: {
      default: new Header({
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          children: [new TextRun({ text: "Customer Segmentation Project | Thiranex Internship", size: 16, color: GRAY })],
        })],
      }),
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [new TextRun({ text: "Page ", size: 16, color: GRAY }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: GRAY })],
        })],
      }),
    },
    children: [
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { after: 60 },
        children: [new TextRun({ text: "Customer Segmentation Project", bold: true, size: 44, color: BLUE })],
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { after: 400 },
        children: [new TextRun({ text: "Data-Driven Customer Analytics & Targeted Insights Report", size: 24, color: GRAY, italics: true })],
      }),

      h1("1. Project Overview"),
      body("This project segments customers based on their behavior and demographics, using unsupervised machine learning to uncover natural groupings within the customer base. The goal is to move from a one-size-fits-all view of customers to a data-driven understanding of who they are, what they value, and how the business should engage each group differently."),
      body("Objective: Segment customers based on purchasing behavior and demographic attributes to enable targeted marketing, retention strategies, and personalized offers."),

      h1("2. Dataset & Features"),
      body("The analysis uses a customer-level dataset (1,000 records) combining demographic and behavioral attributes:"),
      bullet("Demographics: Age, Gender"),
      bullet("Financial: Annual Income"),
      bullet("Engagement: Spending Score (internal 1-100 metric), Purchase Frequency (orders/year)"),
      bullet("Transactional: Average Order Value, Recency (days since last purchase), Tenure (months as customer)"),
      bullet("Preference: Preferred Product Category"),

      h1("3. Methodology"),
      h2("3.1 Data Preparation"),
      body("Numeric features were checked for missing values (none found) and standardized using StandardScaler (zero mean, unit variance) so that features on different scales - e.g. income in dollars vs. frequency in orders/year - contribute equally to distance-based clustering."),
      h2("3.2 Choosing the Number of Segments"),
      body("Two complementary methods were used to select the optimal number of clusters (k):"),
      bullet("Elbow Method - plotting within-cluster sum of squares (inertia) against k and looking for the point of diminishing returns."),
      bullet("Silhouette Score - measuring how well-separated and cohesive clusters are (higher is better, range -1 to 1)."),
      image("visuals/01_elbow_silhouette.png", 560, 350),
      caption("Figure 1: Elbow curve (inertia) and silhouette score across candidate values of k."),
      body("Both metrics pointed to k = 4 as the best trade-off between simplicity and cluster quality, which also aligns with four intuitive, business-recognizable customer archetypes. The final model achieved a silhouette score of 0.356, indicating reasonably well-separated, meaningful clusters for real-world behavioral data."),
      h2("3.3 Clustering Algorithm"),
      body("K-Means clustering (scikit-learn) was applied with k = 4 and 10 random initializations (n_init=10) to avoid poor local minima. Each customer was assigned to exactly one segment based on similarity across all standardized features."),
      h2("3.4 Dimensionality Reduction for Visualization"),
      body("Principal Component Analysis (PCA) reduced the 7 standardized features to 2 dimensions for visualization, retaining 61% of the total variance - enough to clearly separate the four segments visually while keeping the plot interpretable."),

      h1("4. Customer Segments Identified"),
      body("The clustering revealed four distinct, actionable customer segments:"),
      profileTable,
      new Paragraph({ spacing: { before: 200, after: 200 }, children: [] }),

      h2("Segment 1: Premium Loyalists (25.4% of customers)"),
      body("High income, high spending score, frequent purchases, and very recent activity. These are the most valuable customers - they buy often and spend generously across both frequency and order value."),
      body("Strategy: VIP loyalty tiers, early access to new products, personalized concierge service, referral incentives."),

      h2("Segment 2: Budget Shoppers (29.9% of customers)"),
      body("The largest segment. Lower income and order values, but very frequent purchases and recent engagement - they shop often in small amounts."),
      body("Strategy: Volume-based loyalty points, bundle deals, low-cost frequent promotions, subscription/auto-replenish offers."),

      h2("Segment 3: Occasional Big Spenders (19.6% of customers)"),
      body("Buy infrequently but spend the most per order when they do. Moderate recency suggests they are not lost, just infrequent by nature (e.g. big-ticket or seasonal purchases)."),
      body("Strategy: Targeted seasonal campaigns, high-value cross-sell/upsell offers, reminder emails timed to their typical purchase cycle."),

      h2("Segment 4: At-Risk / Dormant (25.1% of customers)"),
      body("Low spending score, very infrequent purchases, and the longest time since last purchase (145+ days average) - a clear churn-risk group."),
      body("Strategy: Win-back campaigns, discount incentives, feedback surveys to diagnose disengagement, re-permission email/SMS outreach."),

      h1("5. Visual Analysis"),
      image("visuals/02_pca_clusters.png", 520, 390),
      caption("Figure 2: Customer segments projected onto 2 principal components, with cluster centroids marked."),
      image("visuals/04_composition_income_spending.png", 560, 240),
      caption("Figure 3: Customer base composition by segment (left) and income vs. spending score by segment (right)."),
      image("visuals/03_segment_profile_bars.png", 560, 340),
      caption("Figure 4: Normalized comparison of average feature values across segments, highlighting each segment's defining traits."),
      image("visuals/05_category_heatmap.png", 520, 300),
      caption("Figure 5: Preferred product category distribution (%) within each segment, useful for category-specific targeting."),

      h1("6. Business Insights & Recommendations"),
      bullet("Premium Loyalists drive disproportionate revenue relative to their size - retention here has the highest ROI."),
      bullet("Budget Shoppers are the largest group by count; small increases in their average order value would meaningfully lift total revenue."),
      bullet("Occasional Big Spenders respond best to event-based or seasonal targeting rather than frequent generic promotions."),
      bullet("At-Risk / Dormant customers need immediate win-back attention before they are lost entirely - recency is the strongest churn signal in the data."),
      bullet("Preferred-category patterns per segment (Figure 5) can guide which products to feature in each segment's marketing emails."),

      h1("7. Tools & Techniques Used"),
      bullet("Python: pandas, NumPy for data handling and feature engineering"),
      bullet("scikit-learn: StandardScaler, KMeans, PCA, silhouette_score"),
      bullet("Matplotlib & Seaborn: all visualizations (elbow curve, PCA scatter, profile bars, heatmap)"),
      bullet("Methodology mirrors what is achievable in Power BI/Tableau using clustering visuals + DAX-calculated RFM scores, for teams preferring a BI-tool workflow"),

      h1("8. Expected Outcome (Achieved)"),
      body("This project delivered hands-on experience in customer analytics, segmentation, and targeted insight generation: an end-to-end pipeline from raw customer data to statistically validated segments to concrete, segment-specific business recommendations - the core skill set requested by the internship task."),

      h1("9. Conclusion"),
      body("The four-segment model provides a clear, interpretable, and actionable view of the customer base. Each segment has a distinct behavioral fingerprint and a corresponding marketing strategy, turning raw transactional data into a decision-ready customer strategy."),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync("Customer_Segmentation_Report.docx", buf);
  console.log("Report written.");
});
