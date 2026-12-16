import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

class RestApi {

    private final List<User> users;

    RestApi(User... users) {
        this.users = new ArrayList<>(Arrays.asList(users));
    }

    String get(String url) {
        if ("/users".equals(url)) {
            return getUsersResponse(null);
        }
        return "";
    }

    String get(String url, JSONObject payload) {
        if ("/users".equals(url)) {
            return getUsersResponse(payload);
        }
        return "";
    }

    String post(String url, JSONObject payload) {
        if ("/add".equals(url)) {
            return addUser(payload);
        } else if ("/iou".equals(url)) {
            return createIou(payload);
        }
        return "";
    }

    private String getUsersResponse(JSONObject payload) {
        List<User> result;
        if (payload != null && payload.has("users")) {
            JSONArray names = payload.getJSONArray("users");
            Set<String> nameSet = new HashSet<>();
            for (int i = 0; i < names.length(); i++) {
                nameSet.add(names.getString(i));
            }
            result = users.stream()
                    .filter(u -> nameSet.contains(u.name()))
                    .sorted(Comparator.comparing(User::name))
                    .collect(Collectors.toList());
        } else {
            result = users.stream()
                    .sorted(Comparator.comparing(User::name))
                    .collect(Collectors.toList());
        }

        JSONArray usersArray = new JSONArray();
        for (User u : result) {
            usersArray.put(u.toJson());
        }
        JSONObject response = new JSONObject();
        response.put("users", usersArray);
        return response.toString();
    }

    private String addUser(JSONObject payload) {
        String name = payload.getString("user");
        User newUser = User.builder().setName(name).build();
        users.add(newUser);
        return newUser.toJson().toString();
    }

    private String createIou(JSONObject payload) {
        String lenderName = payload.getString("lender");
        String borrowerName = payload.getString("borrower");
        double amount = payload.getDouble("amount");

        User lender = findUser(lenderName);
        User borrower = findUser(borrowerName);

        double lenderOwesBorrower = lender.getOwes(borrowerName);

        if (lenderOwesBorrower > 0) {
            if (lenderOwesBorrower >= amount) {
                lender.setOwes(borrowerName, lenderOwesBorrower - amount);
                borrower.setOwedBy(lenderName, lenderOwesBorrower - amount);
            } else {
                lender.removeOwes(borrowerName);
                borrower.removeOwedBy(lenderName);
                double remaining = amount - lenderOwesBorrower;
                borrower.addOwes(lenderName, remaining);
                lender.addOwedBy(borrowerName, remaining);
            }
        } else {
            borrower.addOwes(lenderName, amount);
            lender.addOwedBy(borrowerName, amount);
        }

        List<User> result = Arrays.asList(lender, borrower).stream()
                .sorted(Comparator.comparing(User::name))
                .collect(Collectors.toList());

        JSONArray usersArray = new JSONArray();
        for (User u : result) {
            usersArray.put(u.toJson());
        }
        JSONObject response = new JSONObject();
        response.put("users", usersArray);
        return response.toString();
    }

    private User findUser(String name) {
        return users.stream()
                .filter(u -> u.name().equals(name))
                .findFirst()
                .orElseThrow(() -> new RuntimeException("User not found: " + name));
    }
}
