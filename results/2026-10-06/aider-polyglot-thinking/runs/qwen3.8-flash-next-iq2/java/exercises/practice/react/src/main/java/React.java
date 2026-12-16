import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Function;

public class React {

    public static class Cell<T> {
        protected T value;
        protected boolean changed = false;
        protected List<ComputeCell<T>> dependents = new ArrayList<>();

        public T getValue() {
            return value;
        }

        protected void notifyDependents() {
            if (propagating) {
                for (ComputeCell<T> cell : dependents) {
                    T oldValue = cell.value;
                    List<T> values = new ArrayList<>();
                    for (Cell<T> c : cell.cells) {
                        values.add(c.getValue());
                    }
                    T newValue = cell.function.apply(values);
                    if (!newValue.equals(oldValue)) {
                        cell.value = newValue;
                        cell.changed = true;
                        cell.notifyDependents();
                    }
                }
                return;
            }

            propagating = true;
            for (ComputeCell<T> cell : dependents) {
                T oldValue = cell.value;
                List<T> values = new ArrayList<>();
                for (Cell<T> c : cell.cells) {
                    values.add(c.getValue());
                }
                T newValue = cell.function.apply(values);
                if (!newValue.equals(oldValue)) {
                    cell.value = newValue;
                    cell.changed = true;
                    cell.notifyDependents();
                }
            }
            propagating = false;

            for (ComputeCell<T> cell : dependents) {
                if (cell.changed) {
                    for (Consumer<T> callback : cell.callbacks) {
                        callback.accept(cell.value);
                    }
                    cell.changed = false;
                }
            }
        }
    }

    public static class InputCell<T> extends Cell<T> {
        public void setValue(T newValue) {
            this.value = newValue;
            notifyDependents();
        }
    }

    public static class ComputeCell<T> extends Cell<T> {
        private Function<List<T>, T> function;
        private List<Cell<T>> cells;
        private List<Consumer<T>> callbacks = new ArrayList<>();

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
        ComputeCell<T> cell = new ComputeCell<>();
        cell.function = function;
        cell.cells = cells;
        List<T> values = new ArrayList<>();
        for (Cell<T> c : cells) {
            values.add(c.getValue());
        }
        cell.value = function.apply(values);
        for (Cell<T> c : cells) {
            c.dependents.add(cell);
        }
        return cell;
    }

    private static boolean propagating = false;
}
