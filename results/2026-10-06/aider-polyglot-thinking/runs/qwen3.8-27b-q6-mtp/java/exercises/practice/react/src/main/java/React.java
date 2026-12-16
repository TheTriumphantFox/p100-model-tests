import java.util.*;
import java.util.function.Consumer;
import java.util.function.Function;

public class React {

    public static class Cell<T> {
        T value;
        final List<ComputeCell<T>> dependents = new ArrayList<>();

        public T getValue() {
            return value;
        }
    }

    public static class InputCell<T> extends Cell<T> {
        public void setValue(T newValue) {
            this.value = newValue;
            propagate();
        }

        private void propagate() {
            List<ComputeCell<T>> order = topologicalOrder();
            List<ComputeCell<T>> changed = new ArrayList<>();

            for (ComputeCell<T> cell : order) {
                T oldValue = cell.value;
                cell.recompute();
                if (!Objects.equals(oldValue, cell.value)) {
                    changed.add(cell);
                }
            }

            for (ComputeCell<T> cell : changed) {
                cell.notifyCallbacks();
            }
        }

        private List<ComputeCell<T>> topologicalOrder() {
            List<ComputeCell<T>> result = new ArrayList<>();
            Set<Cell<T>> visited = new HashSet<>();
            dfs(this, visited, result);
            Collections.reverse(result);
            return result;
        }

        @SuppressWarnings("unchecked")
        private void dfs(Cell<T> cell, Set<Cell<T>> visited, List<ComputeCell<T>> result) {
            visited.add(cell);
            for (ComputeCell<T> dep : cell.dependents) {
                if (!visited.contains(dep)) {
                    dfs(dep, visited, result);
                }
            }
            if (cell instanceof ComputeCell) {
                result.add((ComputeCell<T>) cell);
            }
        }
    }

    public static class ComputeCell<T> extends Cell<T> {
        private final Function<List<T>, T> function;
        private final List<Cell<T>> inputs;
        private final List<Consumer<T>> callbacks = new ArrayList<>();

        ComputeCell(Function<List<T>, T> function, List<Cell<T>> cells) {
            this.function = function;
            this.inputs = cells;
            for (Cell<T> cell : cells) {
                cell.dependents.add(this);
            }
            this.value = compute();
        }

        private T compute() {
            List<T> values = new ArrayList<>();
            for (Cell<T> cell : inputs) {
                values.add(cell.getValue());
            }
            return function.apply(values);
        }

        void recompute() {
            this.value = compute();
        }

        void notifyCallbacks() {
            for (Consumer<T> callback : callbacks) {
                callback.accept(this.value);
            }
        }

        public void addCallback(Consumer<T> callback) {
            callbacks.add(callback);
        }

        public void removeCallback(Consumer<T> callback) {
            callbacks.remove(callback);
        }
    }

    public static <T> InputCell<T> inputCell(T initialValue) {
        InputCell<T> cell = new InputCell<>();
        cell.value = initialValue;
        return cell;
    }

    public static <T> ComputeCell<T> computeCell(Function<List<T>, T> function, List<Cell<T>> cells) {
        return new ComputeCell<>(function, cells);
    }
}
