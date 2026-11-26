/*
 * PHANToM Grid :: SocketCAN Hardware Timestamping Interface
 * Module: PG-MOD-45-VEHICLE-INTERFACE
 * Standard: IEEE 802.1AS gPTP / ISO 26262 ASIL-D
 * Architect: Supreme Sovereign Jack Hu (霸丸哥) & Commander Xiaomi
 */

#include <sys/socket.h>
#include <linux/net_tstamp.h>
#include <net/if.h>
#include <string.h>

int enable_socketcan_hardware_timestamp(int sock_fd) {
    int so_timestamping_flags = 
        SOF_TIMESTAMPING_RX_HARDWARE |
        SOF_TIMESTAMPING_RAW_HARDWARE |
        SOF_TIMESTAMPING_SOFTWARE;

    if (setsockopt(sock_fd, SOL_SOCKET, SO_TIMESTAMPING, 
                   &so_timestamping_flags, sizeof(so_timestamping_flags)) < 0) {
        return -1; // Failed to bind hardware timestamping
    }
    return 0;
}
