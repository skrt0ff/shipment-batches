package example;

/** Count full and partial cartons without rounding or overflowing. */
public final class ShipmentPlan {
    private ShipmentPlan() {}

    public static void main(String[] args) {
        if (args.length != 2) {
            fail("usage: shipment-batches ITEMS CAPACITY");
            return;
        }
        try {
            long items = natural(args[0]);
            long capacity = natural(args[1]);
            if (capacity == 0) throw new IllegalArgumentException();
            long full = items / capacity;
            long remainder = items % capacity;
            long cartons = full + (remainder == 0 ? 0 : 1);
            System.out.printf("cartons=%d full=%d remainder=%d%n", cartons, full, remainder);
        } catch (IllegalArgumentException ex) {
            fail("items must be non-negative and capacity positive (64-bit integers)");
        }
    }

    private static long natural(String value) {
        if (!value.matches("[0-9]+")) throw new IllegalArgumentException();
        return Long.parseLong(value);
    }

    private static void fail(String message) {
        System.err.println(message);
        System.exit(2);
    }
}
