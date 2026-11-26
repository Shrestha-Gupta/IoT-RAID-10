from raid.stripe import StripeManager


def main():
    print("=== RAID STRIPE ALTERNATING TEST ===")

    stripe = StripeManager(chunk_size=10)

    data = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    drives = ["D", "E"]

    stripe_map = stripe.create_stripe_map(data, drives)

    print("Data:", data)
    print("Chunk Size:", 10)
    print("Drives:", drives)
    print("Stripe Map:")

    for item in stripe_map:
        print(item)

    expected_drives = ["D", "E", "D"]

    actual_drives = [item["drive"] for item in stripe_map]

    print("Expected Drive Order:", expected_drives)
    print("Actual Drive Order:", actual_drives)

    if actual_drives == expected_drives:
        print("Alternating striping: PASS")
    else:
        print("Alternating striping: FAIL")


if __name__ == "__main__":
    main()