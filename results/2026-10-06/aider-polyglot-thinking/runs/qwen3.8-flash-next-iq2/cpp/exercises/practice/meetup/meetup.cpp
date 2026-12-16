#include "meetup.h"

namespace meetup {

scheduler::scheduler(boost::gregorian::Month month, int year)
    : month_(month), year_(year) {}

boost::gregorian::date scheduler::find_day(boost::gregorian::DaysRange::weekday_enum weekday, int week) const {
    boost::gregorian::date first_day(boost::gregorian::Jan, 1, year_);
    // Find first day of the month
    boost::gregorian::date first_of_month(boost::gregorian::Date(year_, static_cast<int>(month_), 1));
    boost::gregorian::weekday first_weekday(boost::gregorian::Gregorian::month_first_weekday);

    // Calculate the first occurrence of the target weekday in the month
    int first_day_of_week = static_cast<int>(boost::gregorian::weekday(boost::gregorian::Gregorian::month_first_weekday));

    // Use a simpler approach: find the first occurrence of the target weekday
    boost::gregorian::date first_occ_date;
    bool found = false;
    int day = 1;
    while (!found) {
        boost::gregorian::date d(year_, static_cast<int>(month_), day);
        boost::gregorian::weekday wd(d);
        if (static_cast<int>(wd) == static_cast<int>(weekday)) {
            first_occ_date = d;
            found = true;
        }
        ++day;
    }

    int offset = 0;
    switch (week) {
        case 0: offset = 0; break;   // first
        case 1: offset = 7; break;  // second
        case 2: offset = 14; break; // third
        case 3: offset = 21; break; // fourth
        case 4: { // last
            boost::gregorian::date result = first_occ_date + boost::gregorian::days(21);
            boost::gregorian::date next = result + boost::gregorian::days(7);
            if (next.month() == boost::gregorian::Month(month_)) {
                result = next;
            }
            return result;
        }
        case 5: { // teenth
            boost::gregorian::date result = first_occ_date;
            while (result.day() < 13) {
                result += boost::gregorian::days(7);
            }
            return result;
        }
    }

    return first_occ_date + boost::gregorian::days(offset);
}

boost::gregorian::date scheduler::monteenth() const { return find_day(boost::gregorian::DaysRange::Monday, 5); }
boost::gregorian::date scheduler::tuesteenth() const { return find_day(boost::gregorian::DaysRange::Tuesday, 5); }
boost::gregorian::date scheduler::wednesteenth() const { return find_day(boost::gregorian::DaysRange::Wednesday, 5); }
boost::gregorian::date scheduler::thursteenth() const { return find_day(boost::gregorian::DaysRange::Thursday, 5); }
boost::gregorian::date scheduler::friteenth() const { return find_day(boost::gregorian::DaysRange::Friday, 5); }
boost::gregorian::date scheduler::saturteenth() const { return find_day(boost::gregorian::DaysRange::Saturday, 5); }
boost::gregorian::date scheduler::sunteenth() const { return find_day(boost::gregorian::DaysRange::Sunday, 5); }

boost::gregorian::date scheduler::first_monday() const { return find_day(boost::gregorian::DaysRange::Monday, 0); }
boost::gregorian::date scheduler::first_tuesday() const { return find_day(boost::gregorian::DaysRange::Tuesday, 0); }
boost::gregorian::date scheduler::first_wednesday() const { return find_day(boost::gregorian::DaysRange::Wednesday, 0); }
boost::gregorian::date scheduler::first_thursday() const { return find_day(boost::gregorian::DaysRange::Thursday, 0); }
boost::gregorian::date scheduler::first_friday() const { return find_day(boost::gregorian::DaysRange::Friday, 0); }
boost::gregorian::date scheduler::first_saturday() const { return find_day(boost::gregorian::DaysRange::Saturday, 0); }
boost::gregorian::date scheduler::first_sunday() const { return find_day(boost::gregorian::DaysRange::Sunday, 0); }

boost::gregorian::date scheduler::second_monday() const { return find_day(boost::gregorian::DaysRange::Monday, 1); }
boost::gregorian::date scheduler::second_tuesday() const { return find_day(boost::gregorian::DaysRange::Tuesday, 1); }
boost::gregorian::date scheduler::second_wednesday() const { return find_day(boost::gregorian::DaysRange::Wednesday, 1); }
boost::gregorian::date scheduler::second_thursday() const { return find_day(boost::gregorian::DaysRange::Thursday, 1); }
boost::gregorian::date scheduler::second_friday() const { return find_day(boost::gregorian::DaysRange::Friday, 1); }
boost::gregorian::date scheduler::second_saturday() const { return find_day(boost::gregorian::DaysRange::Saturday, 1); }
boost::gregorian::date scheduler::second_sunday() const { return find_day(boost::gregorian::DaysRange::Sunday, 1); }

boost::gregorian::date scheduler::third_monday() const { return find_day(boost::gregorian::DaysRange::Monday, 2); }
boost::gregorian::date scheduler::third_tuesday() const { return find_day(boost::gregorian::DaysRange::Tuesday, 2); }
boost::gregorian::date scheduler::third_wednesday() const { return find_day(boost::gregorian::DaysRange::Wednesday, 2); }
boost::gregorian::date scheduler::third_thursday() const { return find_day(boost::gregorian::DaysRange::Thursday, 2); }
boost::gregorian::date scheduler::third_friday() const { return find_day(boost::gregorian::DaysRange::Friday, 2); }
boost::gregorian::date scheduler::third_saturday() const { return find_day(boost::gregorian::DaysRange::Saturday, 2); }
boost::gregorian::date scheduler::third_sunday() const { return find_day(boost::gregorian::DaysRange::Sunday, 2); }

boost::gregorian::date scheduler::fourth_monday() const { return find_day(boost::gregorian::DaysRange::Monday, 3); }
boost::gregorian::date scheduler::fourth_tuesday() const { return find_day(boost::gregorian::DaysRange::Tuesday, 3); }
boost::gregorian::date scheduler::fourth_wednesday() const { return find_day(boost::gregorian::DaysRange::Wednesday, 3); }
boost::gregorian::date scheduler::fourth_thursday() const { return find_day(boost::gregorian::DaysRange::Thursday, 3); }
boost::gregorian::date scheduler::fourth_friday() const { return find_day(boost::gregorian::DaysRange::Friday, 3); }
boost::gregorian::date scheduler::fourth_saturday() const { return find_day(boost::gregorian::DaysRange::Saturday, 3); }
boost::gregorian::date scheduler::fourth_sunday() const { return find_day(boost::gregorian::DaysRange::Sunday, 3); }

boost::gregorian::date scheduler::last_monday() const { return find_day(boost::gregorian::DaysRange::Monday, 4); }
boost::gregorian::date scheduler::last_tuesday() const { return find_day(boost::gregorian::DaysRange::Tuesday, 4); }
boost::gregorian::date scheduler::last_wednesday() const { return find_day(boost::gregorian::DaysRange::Wednesday, 4); }
boost::gregorian::date scheduler::last_thursday() const { return find_day(boost::gregorian::DaysRange::Thursday, 4); }
boost::gregorian::date scheduler::last_friday() const { return find_day(boost::gregorian::DaysRange::Friday, 4); }
boost::gregorian::date scheduler::last_saturday() const { return find_day(boost::gregorian::DaysRange::Saturday, 4); }
boost::gregorian::date scheduler::last_sunday() const { return find_day(boost::gregorian::DaysRange::Sunday, 4); }

}  // namespace meetup
