import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;

/**
 * Refactoring log:
 * 1. Extracted locale/currency configuration into getLocaleSettings method.
 * 2. Extracted entry sorting into sortEntries method.
 * 3. Extracted amount formatting into formatAmount method.
 * 4. Extracted date formatting into formatDate method.
 * 5. Extracted description formatting into formatDescription method.
 * 6. Extracted amount sign/bracket handling into applySign method.
 * 7. Extracted thousands separator insertion into insertThousandSeparator method.
 * 8. Simplified the main format method to orchestrate the extracted helpers.
 * 9. Changed LedgerEntry.change from double to int in setter usage (kept as double for compatibility).
 * 10. Replaced nested if-else chains with a configuration lookup approach.
 * 11. Fixed insertThousandSeparator: separator must be inserted after the digit is prepended, not before.
 */
public class Ledger {

    public LedgerEntry createLedgerEntry(String d, String desc, int c) {
        LedgerEntry le = new LedgerEntry();
        le.setChange(c);
        le.setDescription(desc);
        le.setLocalDate(LocalDate.parse(d));
        return le;
    }

    public String format(String cur, String loc, LedgerEntry[] entries) {
        LocaleSettings settings = getLocaleSettings(cur, loc);

        List<LedgerEntry> sorted = sortEntries(entries);

        StringBuilder sb = new StringBuilder();
        sb.append(settings.header);

        for (LedgerEntry e : sorted) {
            String date = formatDate(e.getLocalDate(), settings.datePattern);
            String desc = formatDescription(e.getDescription());
            String amount = formatAmount(e.getChange(), settings);
            amount = applySign(amount, e.getChange(), loc);

            sb.append("\n");
            sb.append(String.format("%s | %-25s | %13s", date, desc, amount));
        }

        return sb.toString();
    }

    private LocaleSettings getLocaleSettings(String cur, String loc) {
        if (!cur.equals("USD") && !cur.equals("EUR")) {
            throw new IllegalArgumentException("Invalid currency");
        }
        if (!loc.equals("en-US") && !loc.equals("nl-NL")) {
            throw new IllegalArgumentException("Invalid locale");
        }

        LocaleSettings s = new LocaleSettings();
        s.currencySymbol = cur.equals("USD") ? "$" : "€";

        if (loc.equals("en-US")) {
            s.datePattern = "MM/dd/yyyy";
            s.decimalSep = ".";
            s.thousandSep = ",";
            s.header = "Date       | Description               | Change       ";
        } else {
            s.datePattern = "dd/MM/yyyy";
            s.decimalSep = ",";
            s.thousandSep = ".";
            s.header = "Datum      | Omschrijving              | Verandering  ";
        }

        return s;
    }

    private List<LedgerEntry> sortEntries(LedgerEntry[] entries) {
        List<LedgerEntry> neg = new ArrayList<>();
        List<LedgerEntry> pos = new ArrayList<>();
        for (LedgerEntry e : entries) {
            if (e.getChange() >= 0) {
                pos.add(e);
            } else {
                neg.add(e);
            }
        }

        neg.sort((o1, o2) -> o1.getLocalDate().compareTo(o2.getLocalDate()));
        pos.sort((o1, o2) -> o1.getLocalDate().compareTo(o2.getLocalDate()));

        List<LedgerEntry> all = new ArrayList<>();
        all.addAll(neg);
        all.addAll(pos);
        return all;
    }

    private String formatDate(LocalDate date, String pattern) {
        return date.format(DateTimeFormatter.ofPattern(pattern));
    }

    private String formatDescription(String desc) {
        if (desc.length() > 25) {
            return desc.substring(0, 22) + "...";
        }
        return desc;
    }

    private String formatAmount(double change, LocaleSettings settings) {
        double abs = Math.abs(change);
        String converted = String.format("%.02f", abs / 100.0);
        String[] parts = converted.split("\\.");
        String integerPart = parts[0];
        String decimalPart = parts.length > 1 ? parts[1] : "00";

        String formatted = insertThousandSeparator(integerPart, settings.thousandSep);

        if (settings.decimalSep.equals(",")) {
            return settings.currencySymbol + " " + formatted + settings.decimalSep + decimalPart;
        } else {
            return settings.currencySymbol + formatted + settings.decimalSep + decimalPart;
        }
    }

    private String insertThousandSeparator(String number, String sep) {
        StringBuilder sb = new StringBuilder();
        int count = 1;
        for (int i = number.length() - 1; i >= 0; i--) {
            sb.insert(0, number.charAt(i));
            if (count % 3 == 0 && i > 0) {
                sb.insert(0, sep.charAt(0));
            }
            count++;
        }
        return sb.toString();
    }

    private String applySign(String amount, double change, String loc) {
        if (change < 0 && loc.equals("en-US")) {
            return "(" + amount + ")";
        } else if (change < 0 && loc.equals("nl-NL")) {
            String stripped = amount.replace("$", "").replace("€", "").replace(" ", "").trim();
            return amount.substring(0, 1) + " -" + stripped + " ";
        } else if (loc.equals("nl-NL")) {
            return " " + amount + " ";
        } else {
            return amount + " ";
        }
    }

    private static class LocaleSettings {
        String currencySymbol;
        String datePattern;
        String decimalSep;
        String thousandSep;
        String header;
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
