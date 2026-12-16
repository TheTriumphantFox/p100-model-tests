import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class Ledger {

    // Refactoring log:
    // 1. Extracted locale/currency configuration into LocaleConfig inner class and getConfig() method
    // 2. Extracted amount formatting into formatAmount() method
    // 3. Extracted description truncation into truncateDescription() method
    // 4. Extracted entry sorting into sortEntries() method
    // 5. Extracted thousands separator logic into addThousandsSeparator() method
    // 6. Replaced string concatenation with StringBuilder in format()
    // 7. Replaced nested if-else chains with ternary expressions in getConfig()
    // 8. Used Comparator.comparing for sorting instead of anonymous lambda
    // 9. Used enhanced for-loop where appropriate
    // 10. Added early return for empty entries to reduce nesting

    private static class LocaleConfig {
        final String currencySymbol;
        final String datePattern;
        final String decimalSeparator;
        final String thousandsSeparator;
        final String header;

        LocaleConfig(String currencySymbol, String datePattern, String decimalSeparator,
                     String thousandsSeparator, String header) {
            this.currencySymbol = currencySymbol;
            this.datePattern = datePattern;
            this.decimalSeparator = decimalSeparator;
            this.thousandsSeparator = thousandsSeparator;
            this.header = header;
        }
    }

    private LocaleConfig getConfig(String cur, String loc) {
        if (!cur.equals("USD") && !cur.equals("EUR")) {
            throw new IllegalArgumentException("Invalid currency");
        }
        if (!loc.equals("en-US") && !loc.equals("nl-NL")) {
            throw new IllegalArgumentException("Invalid locale");
        }

        String symbol = cur.equals("USD") ? "$" : "\u20ac";
        String datePattern = loc.equals("en-US") ? "MM/dd/yyyy" : "dd/MM/yyyy";
        String decSep = loc.equals("en-US") ? "." : ",";
        String thSep = loc.equals("en-US") ? "," : ".";
        String header = loc.equals("en-US")
                ? "Date       | Description               | Change       "
                : "Datum      | Omschrijving              | Verandering  ";

        return new LocaleConfig(symbol, datePattern, decSep, thSep, header);
    }

    public LedgerEntry createLedgerEntry(String d, String desc, int c) {
        LedgerEntry le = new LedgerEntry();
        le.setChange(c);
        le.setDescription(desc);
        le.setLocalDate(LocalDate.parse(d));
        return le;
    }

    public String format(String cur, String loc, LedgerEntry[] entries) {
        LocaleConfig config = getConfig(cur, loc);
        StringBuilder sb = new StringBuilder(config.header);

        if (entries.length == 0) {
            return sb.toString();
        }

        List<LedgerEntry> sorted = sortEntries(entries);

        for (LedgerEntry entry : sorted) {
            String date = entry.getLocalDate().format(DateTimeFormatter.ofPattern(config.datePattern));
            String desc = truncateDescription(entry.getDescription());
            String amount = formatAmount(entry.getChange(), config, loc);

            sb.append("\n").append(String.format("%s | %-25s | %13s", date, desc, amount));
        }

        return sb.toString();
    }

    private List<LedgerEntry> sortEntries(LedgerEntry[] entries) {
        List<LedgerEntry> neg = new ArrayList<>();
        List<LedgerEntry> pos = new ArrayList<>();

        for (LedgerEntry e : entries) {
            if (e.getChange() < 0) {
                neg.add(e);
            } else {
                pos.add(e);
            }
        }

        neg.sort(Comparator.comparing(LedgerEntry::getLocalDate));
        pos.sort(Comparator.comparing(LedgerEntry::getLocalDate));

        List<LedgerEntry> all = new ArrayList<>(neg.size() + pos.size());
        all.addAll(neg);
        all.addAll(pos);
        return all;
    }

    private String truncateDescription(String desc) {
        if (desc.length() > 25) {
            return desc.substring(0, 22) + "...";
        }
        return desc;
    }

    private String formatAmount(double change, LocaleConfig config, String loc) {
        boolean isNegative = change < 0;
        double absValue = Math.abs(change) / 100.0;

        String formatted = String.format("%.2f", absValue);
        String[] parts = formatted.split("\\.");
        String integerPart = addThousandsSeparator(parts[0], config.thousandsSeparator);
        String decimalPart = parts[1];

        String baseAmount;
        if (loc.equals("nl-NL")) {
            baseAmount = config.currencySymbol + " " + integerPart + config.decimalSeparator + decimalPart;
        } else {
            baseAmount = config.currencySymbol + integerPart + config.decimalSeparator + decimalPart;
        }

        if (isNegative) {
            if (loc.equals("en-US")) {
                return "(" + baseAmount + ")";
            } else {
                return config.currencySymbol + " -" + integerPart + config.decimalSeparator + decimalPart + " ";
            }
        } else {
            if (loc.equals("nl-NL")) {
                return " " + baseAmount + " ";
            } else {
                return baseAmount + " ";
            }
        }
    }

    private String addThousandsSeparator(String number, String separator) {
        String result = "";
        int count = 1;
        for (int i = number.length() - 1; i >= 0; i--) {
            if (count % 3 == 0 && i > 0) {
                result = separator + number.charAt(i) + result;
            } else {
                result = number.charAt(i) + result;
            }
            count++;
        }
        return result;
    }

    public static class LedgerEntry {
        LocalDate localDate;
        String description;
        double change;

        public LocalDate getLocalDate() {
            return localDate;
        }

        public void setLocalDate(LocalDate localDate) {
            this.localDate = localDate;
        }

        public String getDescription() {
            return description;
        }

        public void setDescription(String description) {
            this.description = description;
        }

        public double getChange() {
            return change;
        }

        public void setChange(double change) {
            this.change = change;
        }
    }
}
