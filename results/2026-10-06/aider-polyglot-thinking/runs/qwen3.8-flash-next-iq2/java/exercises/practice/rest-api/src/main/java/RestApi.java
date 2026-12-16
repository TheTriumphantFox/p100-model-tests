import java.util.ArrayList;
import java.util.List;

import org.json.JSONObject;

class RestApi {

    private final List<User> users;

    RestApi(User... users) {
        this.users = new ArrayList<>();
        for (User user : users) {
            this.users.add(user);
        }
    }

    String get(String url) {
        if (url.equals("/users")) {
            return buildUsersJson(users);
        }
        return null;
    }

    String get(String url, JSONObject payload) {
        if (url.equals("/users")) {
            List<User> filtered = new ArrayList<>();
            for (Object name : payload.getJSONArray("users")) {
                String userName = name.toString();
                for (User user : users) {
                    if (user.name().equals(userName)) {
                        filtered.add(user);
                    }
                }
            }
            return buildUsersJson(filtered);
        }
        return null;
    }

    String post(String url, JSONObject payload) {
        if (url.equals("/add")) {
            String name = payload.getString("user");
            User newUser = User.builder().setName(name).build();
            users.add(newUser);
            return buildUserJson(newUser);
        } else if (url.equals("/iou")) {
            String lender = payload.getString("lender");
            String borrower = payload.getString("borrower");
            double amount = payload.getDouble("amount");

            for (int i = 0; i < users.size(); i++) {
                User user = users.get(i);
                if (user.name().equals(lender)) {
                    User.Builder builder = User.builder().setName(user.name());
                    for (Iou iou : user.owedBy()) {
                        builder.owedBy(iou.name(), iou.amount());
                    }
                    builder.owedBy(borrower, amount);
                    for (Iou iou : user.owes()) {
                        builder.owes(iou.name(), iou.amount());
                    }
                    users.set(i, builder.build());
                } else if (user.name().equals(borrower)) {
                    User.Builder builder = User.builder().setName(user.name());
                    for (Iou iou : user.owes()) {
                        builder.owes(iou.name(), iou.amount());
                    }
                    builder.owes(lender, amount);
                    for (Iou iou : user.owedBy()) {
                        builder.owedBy(iou.name(), iou.amount());
                    }
                    users.set(i, builder.build());
                }
            }

            List<User> affected = new ArrayList<>();
            for (User user : users) {
                if (user.name().equals(lender) || user.name().equals(borrower)) {
                    affected.add(user);
                }
            }
            return buildUsersJson(affected);
        }
        return null;
    }

    private String buildUsersJson(List<User> users) {
        List<User> sorted = new ArrayList<>(users);
        sorted.sort((a, b) -> a.name().compareTo(b.name()));
        StringBuilder sb = new StringBuilder();
        sb.append("{\"users\":[");
        for (int i = 0; i < sorted.size(); i++) {
            if (i > 0) {
                sb.append(",");
            }
            sb.append(buildUserJson(sorted.get(i)));
        }
        sb.append("]}");
        return sb.toString();
    }

    private String buildUserJson(User user) {
        StringBuilder sb = new StringBuilder();
        sb.append("{\"name\":\"").append(user.name()).append("\",");
        sb.append("\"owes\":{");
        List<Iou> owes = user.owes();
        for (int i = 0; i < owes.size(); i++) {
            if (i > 0) {
                sb.append(",");
            }
            sb.append("\"").append(owes.get(i).name()).append("\":").append(owes.get(i).amount());
        }
        sb.append("},\"owed_by\":{");
        List<Iou> owedBy = user.owedBy();
        for (int i = 0; i < owedBy.size(); i++) {
            if (i > 0) {
                sb.append(",");
            }
            sb.append("\"").append(owedBy.get(i).name()).append("\":").append(owedBy.get(i).amount());
        }
        sb.append("},\"balance\":").append(user.balance()).append("}");
        return sb.toString();
    }
}
