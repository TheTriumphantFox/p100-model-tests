import org.json.JSONObject;

import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

/** POJO representing a User in the database. */
public class User {
    private final String name;
    private final Map<String, Double> owes;
    private final Map<String, Double> owedBy;

    private User(String name, Map<String, Double> owes, Map<String, Double> owedBy) {
        this.name = name;
        this.owes = new HashMap<>(owes);
        this.owedBy = new HashMap<>(owedBy);
    }

    public String name() {
        return name;
    }

    /** IOUs this user owes to other users. */
    public Map<String, Double> owes() {
        return Collections.unmodifiableMap(owes);
    }

    /** IOUs other users owe to this user. */
    public Map<String, Double> owedBy() {
        return Collections.unmodifiableMap(owedBy);
    }

    public double balance() {
        double totalOwedBy = 0.0;
        for (double v : owedBy.values()) {
            totalOwedBy += v;
        }
        double totalOwes = 0.0;
        for (double v : owes.values()) {
            totalOwes += v;
        }
        return totalOwedBy - totalOwes;
    }

    public void addOwes(String name, double amount) {
        owes.merge(name, amount, Double::sum);
    }

    public void addOwedBy(String name, double amount) {
        owedBy.merge(name, amount, Double::sum);
    }

    public void setOwes(String name, double amount) {
        if (amount == 0.0) {
            owes.remove(name);
        } else {
            owes.put(name, amount);
        }
    }

    public void setOwedBy(String name, double amount) {
        if (amount == 0.0) {
            owedBy.remove(name);
        } else {
            owedBy.put(name, amount);
        }
    }

    public void removeOwes(String name) {
        owes.remove(name);
    }

    public void removeOwedBy(String name) {
        owedBy.remove(name);
    }

    public double getOwes(String name) {
        return owes.getOrDefault(name, 0.0);
    }

    public double getOwedBy(String name) {
        return owedBy.getOrDefault(name, 0.0);
    }

    public JSONObject toJson() {
        JSONObject json = new JSONObject();
        json.put("name", name);
        json.put("owes", new JSONObject(owes));
        json.put("owedBy", new JSONObject(owedBy));
        json.put("balance", balance());
        return json;
    }

    public static Builder builder() {
        return new Builder();
    }

    public static class Builder {
        private String name;
        private final Map<String, Double> owes = new HashMap<>();
        private final Map<String, Double> owedBy = new HashMap<>();

        public Builder setName(String name) {
            this.name = name;
            return this;
        }

        public Builder owes(String name, double amount) {
            owes.merge(name, amount, Double::sum);
            return this;
        }

        public Builder owedBy(String name, double amount) {
            owedBy.merge(name, amount, Double::sum);
            return this;
        }

        public User build() {
            return new User(name, owes, owedBy);
        }
    }
}
