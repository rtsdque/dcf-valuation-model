"""Build the DCF workbook with LIVE Excel formulas (not pasted Python
values) across Assumptions -> OperatingModel -> WACC -> DCF -> Sensitivity
-> FootballField, so changing one assumption cell flows through every
downstream tab and chart automatically, per the project's explicit
Excel-first, live-formula scope.
"""

import openpyxl
import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell

from data_sourcing import TICKER, pull_market_data
from revenue_fcf_model import (
    REVENUE_GROWTH_ASSUMPTIONS, EBIT_MARGIN_ASSUMPTIONS, TAX_RATE_ASSUMPTION,
)
from terminal_value_model import TERMINAL_GROWTH_RATE, peer_ev_ebitda_median
from sensitivity_model import WACC_RANGE, GROWTH_RANGE, EXIT_MULTIPLE_RANGE
import pandas as pd

RATIO_ANALYSIS_WORKBOOK = r"..\ratio-analysis\output\ratio_analysis.xlsx"


def ref(sheet: str, row: int, col: int) -> str:
    return f"'{sheet}'!{xl_rowcol_to_cell(row, col, row_abs=True, col_abs=True)}"


def load_comps_football_field() -> dict:
    """Reuse the exact peer-comps-implied price ranges already computed and
    committed in the ratio-analysis project, so the two projects' numbers
    stay consistent rather than being re-derived and potentially drifting.
    """
    wb = openpyxl.load_workbook(RATIO_ANALYSIS_WORKBOOK, data_only=True)
    ws = wb["Trading Comps"]
    ranges = {}
    for row in range(14, 18):
        multiple = ws.cell(row=row, column=1).value
        low = ws.cell(row=row, column=2).value
        high = ws.cell(row=row, column=4).value
        ranges[multiple] = (low, high)
    return ranges


def build_workbook(path: str = "output/dcf_valuation.xlsx"):
    market = pull_market_data(TICKER)
    inc = pd.read_csv(f"data/{TICKER}_income_statement.csv", index_col=0)
    cf = pd.read_csv(f"data/{TICKER}_cash_flow.csv", index_col=0)
    inc.columns = cf.columns = [f"FY{-i}" if i else "FY0" for i in range(len(inc.columns))]

    base_revenue = inc.loc["Total Revenue", "FY0"]
    diluted_shares = inc.loc["Diluted Average Shares", "FY0"]
    interest_expense = inc.loc["Interest Expense", "FY0"]
    tax_rate_hist = inc.loc["Tax Provision", "FY0"] / inc.loc["Pretax Income", "FY0"]

    d_and_a_pct = (cf.loc["Depreciation And Amortization", ["FY0", "FY-1", "FY-2"]] /
                   inc.loc["Total Revenue", ["FY0", "FY-1", "FY-2"]]).mean()
    capex_pct = (cf.loc["Capital Expenditure", ["FY0", "FY-1", "FY-2"]] /
                 inc.loc["Total Revenue", ["FY0", "FY-1", "FY-2"]]).mean()
    nwc_pct = (cf.loc["Change In Working Capital", ["FY0", "FY-1", "FY-2"]] /
               inc.loc["Total Revenue", ["FY0", "FY-1", "FY-2"]]).mean()

    exit_multiple = peer_ev_ebitda_median()
    comps_ranges = load_comps_football_field()

    workbook = xlsxwriter.Workbook(path)
    title_fmt = workbook.add_format({"bold": True, "font_size": 14})
    subtitle_fmt = workbook.add_format({"italic": True, "font_color": "#4B5850", "font_size": 10})
    header_fmt = workbook.add_format({"bold": True, "bg_color": "#0F6B5C", "font_color": "white", "border": 1, "align": "center"})
    label_fmt = workbook.add_format({"bold": True})
    input_fmt = workbook.add_format({"bg_color": "#FFF6D9", "border": 1, "num_format": "0.00"})
    input_pct_fmt = workbook.add_format({"bg_color": "#FFF6D9", "border": 1, "num_format": "0.00%"})
    money_fmt = workbook.add_format({"num_format": "#,##0"})
    pct_fmt = workbook.add_format({"num_format": "0.00%"})
    price_fmt = workbook.add_format({"num_format": "$#,##0.00"})
    mult_fmt = workbook.add_format({"num_format": "0.00\"x\""})

    # =========================================================== ASSUMPTIONS
    ws = workbook.add_worksheet("Assumptions")
    ws.write(0, 0, f"{TICKER} DCF — Assumptions (all editable inputs live here)", title_fmt)
    ws.write(1, 0, "Every formula in this workbook traces back to a cell on this tab", subtitle_fmt)

    ws.write(3, 0, "Historical Base (FY0)", label_fmt)
    ws.write(4, 0, "Revenue (FY0)")
    ws.write(4, 1, base_revenue, input_fmt)
    REV0 = ref("Assumptions", 4, 1)

    ws.write(6, 0, "5-Year Forward Assumptions", label_fmt)
    ws.write_row(7, 1, ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], header_fmt)
    ws.write(8, 0, "Revenue Growth %")
    ws.write_row(8, 1, REVENUE_GROWTH_ASSUMPTIONS, input_pct_fmt)
    GROWTH = [ref("Assumptions", 8, c) for c in range(1, 6)]
    ws.write(9, 0, "EBIT Margin %")
    ws.write_row(9, 1, EBIT_MARGIN_ASSUMPTIONS, input_pct_fmt)
    MARGIN = [ref("Assumptions", 9, c) for c in range(1, 6)]

    ws.write(11, 0, "Operating Assumptions (% of revenue, 3yr historical avg)", label_fmt)
    ws.write(12, 0, "D&A % of Revenue")
    ws.write(12, 1, d_and_a_pct, input_pct_fmt)
    DA_PCT = ref("Assumptions", 12, 1)
    ws.write(13, 0, "Capex % of Revenue")
    ws.write(13, 1, capex_pct, input_pct_fmt)
    CAPEX_PCT = ref("Assumptions", 13, 1)
    ws.write(14, 0, "Change in NWC % of Revenue")
    ws.write(14, 1, nwc_pct, input_pct_fmt)
    NWC_PCT = ref("Assumptions", 14, 1)

    ws.write(16, 0, "Tax Rate (effective, FY0)")
    ws.write(16, 1, tax_rate_hist, input_pct_fmt)
    TAX_RATE = ref("Assumptions", 16, 1)

    ws.write(18, 0, "Terminal Value Assumptions", label_fmt)
    ws.write(19, 0, "Terminal Growth Rate (g)")
    ws.write(19, 1, TERMINAL_GROWTH_RATE, input_pct_fmt)
    TERM_G = ref("Assumptions", 19, 1)
    ws.write(20, 0, "Exit Multiple (EV/EBITDA, peer median)")
    ws.write(20, 1, exit_multiple, input_fmt)
    EXIT_MULT = ref("Assumptions", 20, 1)

    ws.write(22, 0, "WACC Inputs", label_fmt)
    ws.write(23, 0, "Risk-Free Rate (10yr Treasury)")
    ws.write(23, 1, market["risk_free_rate"], input_pct_fmt)
    RF = ref("Assumptions", 23, 1)
    ws.write(24, 0, "Beta")
    ws.write(24, 1, market["beta"], input_fmt)
    BETA = ref("Assumptions", 24, 1)
    ws.write(25, 0, "Equity Risk Premium (Damodaran, 2025)")
    ws.write(25, 1, 0.0423, input_pct_fmt)
    ERP = ref("Assumptions", 25, 1)
    ws.write(26, 0, "Interest Expense (FY0)")
    ws.write(26, 1, interest_expense, input_fmt)
    INT_EXP = ref("Assumptions", 26, 1)
    ws.write(27, 0, "Total Debt")
    ws.write(27, 1, market["total_debt"], input_fmt)
    TOTAL_DEBT = ref("Assumptions", 27, 1)
    ws.write(28, 0, "Total Cash")
    ws.write(28, 1, market["total_cash"], input_fmt)
    TOTAL_CASH = ref("Assumptions", 28, 1)
    ws.write(29, 0, "Market Cap (Equity Value)")
    ws.write(29, 1, market["market_cap"], input_fmt)
    MKT_CAP = ref("Assumptions", 29, 1)

    ws.write(31, 0, "Share & Price Data", label_fmt)
    ws.write(32, 0, "Diluted Shares Outstanding (FY0)")
    ws.write(32, 1, diluted_shares, input_fmt)
    SHARES = ref("Assumptions", 32, 1)
    ws.write(33, 0, "Current Market Price")
    ws.write(33, 1, market["current_price"], input_fmt)
    MKT_PRICE = ref("Assumptions", 33, 1)

    ws.set_column(0, 0, 34)
    ws.set_column(1, 5, 13)

    # ======================================================= OPERATING MODEL
    ws = workbook.add_worksheet("OperatingModel")
    ws.write(0, 0, f"{TICKER} DCF — Operating Model (5-Year Unlevered FCF Build)", title_fmt)
    ws.write_row(3, 1, ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], header_fmt)

    REVENUE_ROW, MARGIN_ROW, EBIT_ROW, NOPAT_ROW = 4, 5, 6, 7
    DA_ROW, CAPEX_ROW, NWC_ROW, FCF_ROW, EBITDA_ROW = 8, 9, 10, 11, 12

    ws.write(REVENUE_ROW, 0, "Revenue")
    ws.write(MARGIN_ROW, 0, "EBIT Margin")
    ws.write(EBIT_ROW, 0, "EBIT")
    ws.write(NOPAT_ROW, 0, "NOPAT (tax-effected EBIT)")
    ws.write(DA_ROW, 0, "D&A")
    ws.write(CAPEX_ROW, 0, "Capex")
    ws.write(NWC_ROW, 0, "Change in NWC")
    ws.write(FCF_ROW, 0, "Unlevered FCF", label_fmt)
    ws.write(EBITDA_ROW, 0, "EBITDA")

    for i, col in enumerate(range(1, 6)):
        prior_rev = REV0 if i == 0 else ref("OperatingModel", REVENUE_ROW, col - 1)
        ws.write_formula(REVENUE_ROW, col, f"={prior_rev}*(1+{GROWTH[i]})", money_fmt)
        rev_cell = ref("OperatingModel", REVENUE_ROW, col)

        ws.write_formula(MARGIN_ROW, col, f"={MARGIN[i]}", pct_fmt)
        margin_cell = ref("OperatingModel", MARGIN_ROW, col)

        ws.write_formula(EBIT_ROW, col, f"={rev_cell}*{margin_cell}", money_fmt)
        ebit_cell = ref("OperatingModel", EBIT_ROW, col)

        ws.write_formula(NOPAT_ROW, col, f"={ebit_cell}*(1-{TAX_RATE})", money_fmt)
        nopat_cell = ref("OperatingModel", NOPAT_ROW, col)

        ws.write_formula(DA_ROW, col, f"={rev_cell}*{DA_PCT}", money_fmt)
        da_cell = ref("OperatingModel", DA_ROW, col)

        ws.write_formula(CAPEX_ROW, col, f"={rev_cell}*{CAPEX_PCT}", money_fmt)
        capex_cell = ref("OperatingModel", CAPEX_ROW, col)

        ws.write_formula(NWC_ROW, col, f"={rev_cell}*{NWC_PCT}", money_fmt)
        nwc_cell = ref("OperatingModel", NWC_ROW, col)

        ws.write_formula(FCF_ROW, col, f"={nopat_cell}+{da_cell}+{capex_cell}+{nwc_cell}", money_fmt)
        ws.write_formula(EBITDA_ROW, col, f"={ebit_cell}+{da_cell}", money_fmt)

    ws.set_column(0, 0, 26)
    ws.set_column(1, 5, 15)

    FCF_CELLS = [ref("OperatingModel", FCF_ROW, c) for c in range(1, 6)]
    FCF5 = FCF_CELLS[4]
    EBITDA5 = ref("OperatingModel", EBITDA_ROW, 5)

    # ================================================================= WACC
    ws = workbook.add_worksheet("WACC")
    ws.write(0, 0, f"{TICKER} DCF — WACC", title_fmt)
    ws.write(2, 0, "Cost of Equity (CAPM)")
    ws.write_formula(2, 1, f"={RF}+{BETA}*{ERP}", pct_fmt)
    COE = ref("WACC", 2, 1)
    ws.write(3, 0, "Cost of Debt (pre-tax)")
    ws.write_formula(3, 1, f"={INT_EXP}/{TOTAL_DEBT}", pct_fmt)
    COD_PRETAX = ref("WACC", 3, 1)
    ws.write(4, 0, "Cost of Debt (after-tax)")
    ws.write_formula(4, 1, f"={COD_PRETAX}*(1-{TAX_RATE})", pct_fmt)
    COD_AFTERTAX = ref("WACC", 4, 1)
    ws.write(5, 0, "Equity Weight")
    ws.write_formula(5, 1, f"={MKT_CAP}/({MKT_CAP}+{TOTAL_DEBT})", pct_fmt)
    EQ_WEIGHT = ref("WACC", 5, 1)
    ws.write(6, 0, "Debt Weight")
    ws.write_formula(6, 1, f"={TOTAL_DEBT}/({MKT_CAP}+{TOTAL_DEBT})", pct_fmt)
    DEBT_WEIGHT = ref("WACC", 6, 1)
    ws.write(8, 0, "WACC", label_fmt)
    ws.write_formula(8, 1, f"={EQ_WEIGHT}*{COE}+{DEBT_WEIGHT}*{COD_AFTERTAX}", pct_fmt)
    WACC = ref("WACC", 8, 1)
    ws.set_column(0, 0, 26)
    ws.set_column(1, 1, 13)

    # ================================================================== DCF
    ws = workbook.add_worksheet("DCF")
    ws.write(0, 0, f"{TICKER} DCF — Discounting & Implied Share Price", title_fmt)
    ws.write_row(3, 1, ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], header_fmt)
    ws.write(4, 0, "Unlevered FCF")
    ws.write(5, 0, "Discount Factor")
    ws.write(6, 0, "PV of FCF")
    for i, col in enumerate(range(1, 6), start=1):
        ws.write_formula(4, col, f"={FCF_CELLS[i - 1]}", money_fmt)
        ws.write_formula(5, col, f"=1/(1+{WACC})^{i}", pct_fmt)
        pv_cell = ref("DCF", 6, col)
        ws.write_formula(6, col, f"={ref('DCF', 4, col)}*{ref('DCF', 5, col)}", money_fmt)

    PV_FCF_RANGE = f"{ref('DCF', 6, 1)}:{ref('DCF', 6, 5)}"
    ws.write(8, 0, "Sum of PV(FCFs), Years 1-5", label_fmt)
    ws.write_formula(8, 1, f"=SUM({PV_FCF_RANGE})", money_fmt)
    SUM_PV_FCF = ref("DCF", 8, 1)

    NET_DEBT_FORMULA = f"({TOTAL_DEBT}-{TOTAL_CASH})"

    ws.write(11, 0, "Gordon Growth Method", label_fmt)
    ws.write(12, 0, "Terminal Value")
    ws.write_formula(12, 1, f"={FCF5}*(1+{TERM_G})/({WACC}-{TERM_G})", money_fmt)
    TV_GG = ref("DCF", 12, 1)
    ws.write(13, 0, "PV of Terminal Value")
    ws.write_formula(13, 1, f"={TV_GG}/(1+{WACC})^5", money_fmt)
    PV_TV_GG = ref("DCF", 13, 1)
    ws.write(14, 0, "Enterprise Value")
    ws.write_formula(14, 1, f"={SUM_PV_FCF}+{PV_TV_GG}", money_fmt)
    EV_GG = ref("DCF", 14, 1)
    ws.write(15, 0, "Equity Value")
    ws.write_formula(15, 1, f"={EV_GG}-{NET_DEBT_FORMULA}", money_fmt)
    EQUITY_GG = ref("DCF", 15, 1)
    ws.write(16, 0, "Implied Share Price", label_fmt)
    ws.write_formula(16, 1, f"={EQUITY_GG}/{SHARES}", price_fmt)
    PRICE_GG = ref("DCF", 16, 1)

    ws.write(18, 0, "Exit Multiple Method", label_fmt)
    ws.write(19, 0, "Terminal Value")
    ws.write_formula(19, 1, f"={EBITDA5}*{EXIT_MULT}", money_fmt)
    TV_EXIT = ref("DCF", 19, 1)
    ws.write(20, 0, "PV of Terminal Value")
    ws.write_formula(20, 1, f"={TV_EXIT}/(1+{WACC})^5", money_fmt)
    PV_TV_EXIT = ref("DCF", 20, 1)
    ws.write(21, 0, "Enterprise Value")
    ws.write_formula(21, 1, f"={SUM_PV_FCF}+{PV_TV_EXIT}", money_fmt)
    EV_EXIT = ref("DCF", 21, 1)
    ws.write(22, 0, "Equity Value")
    ws.write_formula(22, 1, f"={EV_EXIT}-{NET_DEBT_FORMULA}", money_fmt)
    EQUITY_EXIT = ref("DCF", 22, 1)
    ws.write(23, 0, "Implied Share Price", label_fmt)
    ws.write_formula(23, 1, f"={EQUITY_EXIT}/{SHARES}", price_fmt)
    PRICE_EXIT = ref("DCF", 23, 1)

    ws.write(25, 0, "Current Market Price")
    ws.write_formula(25, 1, f"={MKT_PRICE}", price_fmt)
    ws.write(26, 0, "Gap vs. Market — Gordon Growth")
    ws.write_formula(26, 1, f"={PRICE_GG}/{MKT_PRICE}-1", pct_fmt)
    ws.write(27, 0, "Gap vs. Market — Exit Multiple")
    ws.write_formula(27, 1, f"={PRICE_EXIT}/{MKT_PRICE}-1", pct_fmt)

    ws.set_column(0, 0, 30)
    ws.set_column(1, 5, 15)

    # ========================================================= SENSITIVITY
    ws = workbook.add_worksheet("Sensitivity")
    ws.write(0, 0, f"{TICKER} DCF — Sensitivity Analysis", title_fmt)
    ws.write(1, 0, "Each cell is a live formula (xlsxwriter can't create a native Excel Data Table), so every value below recalculates if the Assumptions tab changes", subtitle_fmt)

    ws.write(3, 0, "Gordon Growth: WACC (rows) x Terminal Growth Rate (cols)", label_fmt)
    ws.write(4, 0, "WACC \\ g")
    ws.write_row(4, 1, GROWTH_RANGE, header_fmt)
    for r, w in enumerate(WACC_RANGE):
        row = 5 + r
        ws.write(row, 0, w, pct_fmt)
        w_cell = ref("Sensitivity", row, 0)
        for c, g in enumerate(GROWTH_RANGE):
            col = 1 + c
            g_cell = ref("Sensitivity", 4, col)
            pv_fcfs_formula = "+".join(
                f"{FCF_CELLS[y]}/(1+{w_cell})^{y + 1}" for y in range(5)
            )
            tv_formula = f"({FCF5}*(1+{g_cell})/({w_cell}-{g_cell}))/(1+{w_cell})^5"
            price_formula = f"=(({pv_fcfs_formula})+{tv_formula}-{NET_DEBT_FORMULA})/{SHARES}"
            ws.write_formula(row, col, price_formula, price_fmt)

    EXIT_START_ROW = 5 + len(WACC_RANGE) + 2
    ws.write(EXIT_START_ROW - 1, 0, "Exit Multiple: WACC (rows) x Exit Multiple (cols)", label_fmt)
    ws.write(EXIT_START_ROW, 0, "WACC \\ Multiple")
    for c, m in enumerate(EXIT_MULTIPLE_RANGE):
        ws.write(EXIT_START_ROW, 1 + c, m, mult_fmt)
    for r, w in enumerate(WACC_RANGE):
        row = EXIT_START_ROW + 1 + r
        ws.write(row, 0, w, pct_fmt)
        w_cell = ref("Sensitivity", row, 0)
        for c, m in enumerate(EXIT_MULTIPLE_RANGE):
            col = 1 + c
            m_cell = ref("Sensitivity", EXIT_START_ROW, col)
            pv_fcfs_formula = "+".join(
                f"{FCF_CELLS[y]}/(1+{w_cell})^{y + 1}" for y in range(5)
            )
            tv_formula = f"({EBITDA5}*{m_cell})/(1+{w_cell})^5"
            price_formula = f"=(({pv_fcfs_formula})+{tv_formula}-{NET_DEBT_FORMULA})/{SHARES}"
            ws.write_formula(row, col, price_formula, price_fmt)

    ws.set_column(0, 0, 16)
    ws.set_column(1, 5, 12)

    # ========================================================= FOOTBALLFIELD
    ws = workbook.add_worksheet("FootballField")
    ws.write(0, 0, f"{TICKER} — Combined Valuation Football Field", title_fmt)
    ws.write(1, 0, "DCF ranges are live (min/max of the Sensitivity tab grids); comps ranges are static values carried over from the ratio-analysis project", subtitle_fmt)

    ws.write_row(3, 0, ["Method", "Low", "Range (High-Low)", "High"], header_fmt)
    row = 4

    gg_grid_range = f"{ref('Sensitivity', 5, 1)}:{ref('Sensitivity', 9, 5)}"
    exit_grid_range = f"{ref('Sensitivity', EXIT_START_ROW + 1, 1)}:{ref('Sensitivity', EXIT_START_ROW + 5, 5)}"

    ws.write(row, 0, "DCF (Gordon Growth)")
    ws.write_formula(row, 1, f"=MIN({gg_grid_range})", price_fmt)
    ws.write_formula(row, 3, f"=MAX({gg_grid_range})", price_fmt)
    ws.write_formula(row, 2, f"={ref('FootballField', row, 3)}-{ref('FootballField', row, 1)}", price_fmt)
    row += 1

    ws.write(row, 0, "DCF (Exit Multiple)")
    ws.write_formula(row, 1, f"=MIN({exit_grid_range})", price_fmt)
    ws.write_formula(row, 3, f"=MAX({exit_grid_range})", price_fmt)
    ws.write_formula(row, 2, f"={ref('FootballField', row, 3)}-{ref('FootballField', row, 1)}", price_fmt)
    row += 1

    for method, (low, high) in comps_ranges.items():
        ws.write(row, 0, f"Comps ({method})")
        ws.write(row, 1, low, price_fmt)
        ws.write(row, 3, high, price_fmt)
        ws.write_formula(row, 2, f"={ref('FootballField', row, 3)}-{ref('FootballField', row, 1)}", price_fmt)
        row += 1

    data_end = row - 1
    ws.write(row + 1, 0, "Current Market Price")
    ws.write_formula(row + 1, 1, f"={MKT_PRICE}", price_fmt)

    chart = workbook.add_chart({"type": "bar", "subtype": "stacked"})
    chart.add_series({
        "name": "Low", "categories": ["FootballField", 4, 0, data_end, 0],
        "values": ["FootballField", 4, 1, data_end, 1],
        "fill": {"none": True}, "border": {"none": True},
    })
    chart.add_series({
        "name": "Implied Range", "categories": ["FootballField", 4, 0, data_end, 0],
        "values": ["FootballField", 4, 2, data_end, 2],
        "fill": {"color": "#0F6B5C"},
    })
    chart.set_title({"name": f"{TICKER} — DCF vs. Trading Comps Implied Valuation Range"})
    chart.set_legend({"position": "none"})
    chart.set_size({"width": 560, "height": 320})
    ws.insert_chart(3, 5, chart)

    ws.set_column(0, 0, 22)
    ws.set_column(1, 4, 13)

    workbook.close()
    print(f"workbook written to {path}")


if __name__ == "__main__":
    build_workbook()
